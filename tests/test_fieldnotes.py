from datetime import date, timedelta
from re import DOTALL, findall

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import inspect

from app.db import ROOT
from app.domain import london_date, monday, today
from app.main import create_app
from app.models import Entry, Investigation


def client_for(path):
    return TestClient(create_app(path), base_url="http://127.0.0.1:8767")


@pytest.fixture
def client(tmp_path):
    with client_for(tmp_path / "fieldnotes.sqlite3") as session:
        session.get("/")
        yield session


def post(client, path, **fields):
    return client.post(
        path, data={"csrf": client.cookies["fieldnotes_csrf"], **fields}, follow_redirects=False
    )


def created_id(response):
    assert response.status_code == 303, response.text
    return int(response.headers["location"].split("?")[0].rsplit("/", 1)[1])


def export(client):
    return client.get("/export/json").json()


@pytest.mark.parametrize(
    "path",
    [
        "/",
        "/week",
        "/projects",
        "/projects/new",
        "/workbench",
        "/workbench/new",
        "/logbook",
        "/entries/new",
        "/toolkit",
        "/toolkit/verification",
        "/review",
        "/review/new",
        "/search",
        "/calendar",
        "/export/json",
        "/export/md",
    ],
)
def test_primary_routes_render(client, path):
    response = client.get(path)
    assert response.is_success
    assert response.headers["Cache-Control"] == "no-store"


def test_quick_capture_persists_across_app_restart(tmp_path):
    path = tmp_path / "notebook.sqlite3"
    with client_for(path) as client:
        home = client.get("/")
        assert "No entries for today" in home.text
        response = post(
            client, "/entries/new", origin="today", content="A rerun changed the row count."
        )
        assert response.headers["location"] == "/?notice=saved"
        item = export(client)["entries"][0]
        assert item["project_id"] is None and item["investigation_id"] is None
        assert item["kind"] == "" and item["activity_date"] == today().isoformat()
        assert item["created_at"].endswith("+00:00")
        assert "alembic_version" in inspect(client.app.state.engine).get_table_names()
    with client_for(path) as client:
        assert "A rerun changed the row count." in client.get("/").text
        assert export(client)["entries"] == [item]


def test_learning_workflow_links_original_question_and_review_evidence(client):
    question = "What happens if I run the same batch twice?"
    post(client, "/entries/new", origin="today", content=question)
    source = export(client)["entries"][0]["id"]
    assert f"/workbench/new?entry_id={source}" in client.get(f"/entries/{source}").text

    form = client.get(f"/workbench/new?entry_id={source}")
    assert question in form.text
    assert f'name="source_entry_id" value="{source}"' in form.text
    fields = {"title": question, "problem": question, "source_entry_id": source}
    investigation = created_id(post(client, "/workbench/new", **fields))
    assert created_id(post(client, "/workbench/new", **fields)) == investigation
    assert len(export(client)["investigations"]) == 1
    original = export(client)["entries"][0]
    assert original["content"] == question and original["investigation_id"] is None
    assert original["started_investigation_id"] == investigation

    workbench = client.get(f"/workbench/{investigation}").text
    assert f'href="/entries/{source}">Original logbook entry' in workbench
    for step, kind in (
        ("predict", "Hypothesis"),
        ("test", "Verification"),
        ("reflect", "Reflection"),
    ):
        assert f"&amp;practice={step}" in workbench
        entry_form = client.get(f"/entries/new?investigation={investigation}&practice={step}")
        assert f'value="{kind}" selected' in entry_form.text
    assert client.get("/entries/new?practice=predict").status_code == 422

    prediction = created_id(
        post(
            client,
            "/entries/new",
            investigation_id=investigation,
            kind="Hypothesis",
            question="design",
            content="I expect two rows after the rerun.",
            notebook="Notebook A, p. 3",
        )
    )
    evidence = created_id(
        post(
            client,
            "/entries/new",
            investigation_id=investigation,
            kind="Verification",
            question="verify",
            content="One invented key produced two rows after an append and replay.",
        )
    )
    assert "Notebook A, p. 3" in client.get(f"/entries/{prediction}").text
    assert "Review what I learned" in client.get(f"/entries/{evidence}").text
    form = client.get(f"/review/new?kind=Learning%20progress&entry_id={evidence}").text
    assert f'name="evidence" value="{evidence}" checked' in form
    review = created_id(
        post(
            client,
            "/review/new",
            kind="Learning progress",
            title="Repeatable batch loads",
            evidence=evidence,
            demonstrates="Blind append duplicates an invented key after a replay.",
            practice_gap="Try a keyed update.",
            next_practice="Replay with a changed value under the same key.",
        )
    )
    detail = client.get(f"/review/{review}").text
    assert f"/entries/{evidence}" in detail and "Replay with a changed value" in detail
    assert f"/entries/new?investigation={investigation}&amp;practice=predict" in detail
    assert "Repeatable batch loads" in client.get("/search?q=keyed%20update&group=Reviews").text
    assert f"[{investigation}](#investigation-{investigation})" in client.get("/export/md").text


def test_existing_database_preserves_logbook_entries_when_adding_source_links(tmp_path):
    path = tmp_path / "fieldnotes.sqlite3"
    with client_for(path) as client:
        client.get("/")
        item = created_id(post(client, "/entries/new", content="A previously saved question."))
        old_record = export(client)["entries"][0]
        config = Config()
        config.set_main_option("script_location", str(ROOT / "migrations").replace("%", "%%"))
        with client.app.state.engine.begin() as connection:
            config.attributes["connection"] = connection
            command.downgrade(config, "0001")
            assert "started_investigation_id" not in {
                col["name"] for col in inspect(connection).get_columns("entries")
            }
    with client_for(path) as client:
        assert export(client)["entries"] == [old_record]
        assert f"/workbench/new?entry_id={item}" in client.get(f"/entries/{item}").text


def test_associations_and_investigation_evidence(client):
    project = created_id(post(client, "/projects/new", name="Transactions"))
    second = created_id(post(client, "/projects/new", name="Moving pipeline"))
    start = created_id(
        post(
            client,
            "/workbench/new",
            title="Investigate retries",
            project_id=project,
            understanding="The target may append on every retry.",
            next_step="Check the merge.",
        )
    )
    original = created_id(
        post(
            client,
            "/entries/new",
            content="Duplicate identifiers in source",
            kind="Hypothesis",
            investigation_id=start,
            project_id=project,
            stage="Understand",
            question="understand",
        )
    )
    followup = created_id(
        post(
            client,
            "/entries/new",
            content="Identifiers were unique",
            kind="Verification",
            investigation_id=start,
            supersedes_id=original,
            stage="Verify",
            question="verify",
            evidence="Checked 12 distinct keys in fixture.",
            notebook="Notebook A, p. 24",
        )
    )
    bad = post(client, "/entries/new", content="wrong", investigation_id=start, project_id=second)
    assert bad.status_code == 422
    assert "Identifiers were unique" in client.get(f"/projects/{project}").text
    assert "Identifiers were unique" in client.get(f"/workbench/{start}").text
    assert "Duplicate identifiers in source" in client.get(f"/entries/{original}").text
    assert f"Earlier record #{original}" in client.get(f"/entries/{followup}").text
    assert (
        post(
            client, f"/workbench/{start}/edit", title="Investigate retries", project_id=second
        ).status_code
        == 303
    )
    assert "Identifiers were unique" in client.get(f"/projects/{second}").text
    assert "Identifiers were unique" not in client.get(f"/projects/{project}").text

    assert (
        post(
            client,
            f"/entries/{followup}/edit",
            content="Identifiers were unique across all files",
            investigation_id=start,
            supersedes_id=original,
            evidence="Checked 12 distinct keys in fixture.",
        ).status_code
        == 303
    )
    previous = export(client)["entry_revisions"][0]["previous"]
    assert previous["content"] == "Identifiers were unique"
    assert previous["supersedes_id"] == original
    assert "Edit history" in client.get(f"/entries/{followup}").text


@pytest.mark.parametrize("mode", ["Guided", "Structured", "Independent"])
def test_workbench_guidance_and_reopening(client, mode):
    identifier = created_id(
        post(client, "/workbench/new", title="Intermittent step", guidance=mode)
    )
    verify = client.get(f"/workbench/{identifier}?question=verify")
    assert "How do we know it works?" in verify.text
    assert ("What did I actually observe?" in verify.text) == (mode == "Guided")
    assert ("Five engineering questions</summary>" in verify.text) == (mode == "Independent")
    assert (
        post(
            client, f"/workbench/{identifier}/settings", status="Closed", question="verify"
        ).status_code
        == 303
    )
    assert "Reopen" in client.get(f"/workbench/{identifier}").text
    assert (
        post(
            client, f"/workbench/{identifier}/settings", status="Open", guidance="Independent"
        ).status_code
        == 303
    )
    assert export(client)["investigations"][0]["status"] == "Open"


def test_week_sections_and_london_day_boundary(client):
    selected = date(2026, 3, 29)
    previous = monday(selected)
    following = previous + timedelta(days=7)
    assert previous == date(2026, 3, 23)
    assert london_date("2026-03-29T23:15:00+00:00") == following
    assert london_date("2026-10-24T23:15:00+00:00") == date(2026, 10, 25)
    post(client, f"/week/{previous}/intentions", focus="Understand late records")
    post(client, f"/week/{previous}/reflection", learn="Retries and replays need separate tests.")
    post(client, f"/week/{previous}/intentions", focus="Revise my intention")
    post(client, "/day", intentions="Improve the fixture")
    post(client, "/entries/new", content="Sunday verification", activity_date=selected)
    post(client, "/entries/new", content="Monday verification", activity_date=following)
    result = client.get(f"/week?day={selected}").text
    assert "Revise my intention" in result
    assert "Retries and replays need separate tests." in result
    assert "Sunday verification" in result and "Monday verification" not in result
    assert "Improve the fixture" in client.get("/").text
    assert len(export(client)["weeks"]) == 1


def test_search_and_portable_exports(client):
    project = created_id(
        post(client, "/projects/new", name="Méridian ledger", purpose="Reconciling batches")
    )
    item = created_id(
        post(
            client,
            "/entries/new",
            content="Rerun key set matches",
            kind="Verification",
            project_id=project,
            evidence="SELECT COUNT(*) from fixture",
            activity_date="2025-11-02",
        )
    )
    match = client.get(
        "/search",
        params={
            "q": "key SELECT",
            "kind": "Verification",
            "group": "Entries",
            "project_id": project,
            "start_date": "2025-11-02",
            "end_date": "2025-11-02",
        },
    )
    assert f"/entries/{item}" in match.text
    not_in_date = client.get("/search?q=rerun&start_date=2025-11-03")
    assert "0 results" in not_in_date.text
    assert "Méridian ledger" in client.get("/search?q=MÉRIDIAN").text
    assert "Architecture decision record" in client.get("/search?q=architecture&group=Toolkit").text
    result = client.get("/export/md")
    assert result.headers["content-type"].startswith("text/markdown")
    assert result.headers["content-disposition"] == 'attachment; filename="fieldnotes.md"'
    assert "[1](#project-1)" in result.text and "2025-11-02" in result.text
    assert export(client)["entries"][0]["evidence"] == "SELECT COUNT(*) from fixture"


def test_review_points_to_real_evidence_and_excludes_examples(client):
    example = post(client, "/workbench/example")
    assert example.status_code == 303
    assert post(client, "/workbench/example").headers["location"] == example.headers["location"]
    example_entry = export(client)["entries"][0]
    item = created_id(post(client, "/entries/new", content="Verified keys against a real fixture."))
    assert (
        "Significant technical decisions"
        in client.get("/review/new?kind=Project%20retrospective").text
    )
    assert (
        post(
            client, "/review/new", title="Fiction rejected", evidence=example_entry["id"]
        ).status_code
        == 422
    )
    review = created_id(
        post(
            client,
            "/review/new",
            title="Retry retrospective",
            kind="Project retrospective",
            evidence=item,
            verification="Observed identical results.",
        )
    )
    response = client.get(f"/review/{review}")
    assert f"/entries/{item}" in response.text and "Observed identical results" in response.text
    assert "Verified keys against a real fixture" in client.get("/review").text
    assert "I suspect the feed" not in client.get("/review").text
    assert export(client)["review_evidence"] == [{"review_id": review, "entry_id": item}]
    assert "[1](#entry-1)" not in client.get("/export/md").text
    assert f"[{item}](#entry-{item})" in client.get("/export/md").text


def test_input_validation_and_escaping(client):
    assert post(client, "/entries/new", content="   ").status_code == 422
    assert post(client, "/entries/new", content="x" * 16001).status_code == 422
    assert (
        post(client, "/entries/new", content="Invalid date", activity_date="2026-02-31").status_code
        == 422
    )
    assert post(client, "/entries/new", content="Invalid type", kind="fake type").status_code == 422
    assert (
        post(client, "/entries/new", content="Invalid project", project_id="9999").status_code
        == 422
    )
    assert (
        post(
            client, "/projects/new", name="Dates", start_date="2026-04-02", end_date="2026-04-01"
        ).status_code
        == 422
    )
    assert (
        client.post("/entries/new", data={"content": "untrusted", "csrf": "wrong"}).status_code
        == 403
    )
    assert client.get("/", headers={"Host": "untrusted.example.org"}).status_code == 400
    entry = created_id(post(client, "/entries/new", content="<script>window.x=1</script>"))
    result = client.get(f"/entries/{entry}")
    assert "&lt;script&gt;window.x=1&lt;/script&gt;" in result.text
    assert "frame-ancestors 'none'" in result.headers["Content-Security-Policy"]


def test_instrument_handbook_cards_link_to_each_other(client):
    handbook = client.get("/toolkit").text
    assert "Instrument handbook" in handbook
    cards = client.app.state.techniques
    assert len({card.reference for card in cards.values()}) == len(cards)

    for slug, card in cards.items():
        path = f"/toolkit/{slug}"
        assert f'href="{path}"' in handbook
        response = client.get(path)
        assert response.is_success
        for text in (card.reference, "When to use it", "Method", "Associated techniques"):
            assert text in response.text
        assert "The Major's remarks" in response.text
        related = findall(r'href="/toolkit/([^"]+)"', response.text)
        assert related and all(target in cards for target in related)
        assert not findall(r'href="[^"]+\.md"', response.text)

    debugger = client.get("/toolkit/debugger").text
    assert "FIELDNOTES · INSTRUMENT HANDBOOK · 004" in debugger
    assert "Establish a breakpoint." in debugger
    assert 'href="/toolkit/desk-check"' in debugger
    assert "The Debugger" in client.get("/toolkit?question=Verify").text
    assert "The Debugger" in client.get("/search?q=breakpoint&group=Toolkit").text


def test_toolkit_template_prefills_an_entry(client):
    investigation = created_id(post(client, "/workbench/new", title="Verify pipeline"))
    response = client.get(
        f"/entries/new?technique=verification&investigation={investigation}&question=verify"
    )
    assert response.status_code == 200
    assert "Acceptance criterion:" in response.text
    assert "Template from" in response.text
    assert "Verification plan" in client.get("/toolkit?question=Verify").text


@pytest.mark.parametrize(
    ("tool", "query", "prompt"),
    [
        ("assessment", "opportunity assessment", "What happens if nothing changes?"),
        ("decision", "automation decision", "Identify the constraint"),
        ("matrix", "value effort matrix", "Strategic projects"),
        ("roi", "automation roi", "Monthly maintenance hours"),
    ],
)
def test_opportunity_tools(client, tool, query, prompt):
    path = f"/toolkit/opportunities/{tool}"
    assert path in client.get("/search", params={"q": query, "group": "Toolkit"}).text
    response = client.get(path)
    assert response.is_success
    assert prompt in response.text
    assert 'aria-current="page"' in response.text
    assert 'action="/entries/new"' in response.text
    assert client.cookies["fieldnotes_csrf"] in response.text


def test_opportunity_navigation(client):
    for path in ("/workbench", "/toolkit"):
        assert "/toolkit/opportunities/assessment" in client.get(path).text
    assert client.get("/toolkit/opportunities/unknown").status_code == 404
    assert client.get("/toolkit/verification").is_success


def test_assessment_save_with_and_without_project(client):
    project = created_id(post(client, "/projects/new", name="Invoice checks"))
    html = client.get("/toolkit/opportunities/assessment").text
    form = html.split('id="save-tool">', 1)[1].split("</form>", 1)[0]
    assert 'name="project_id"' in form
    assert '<option value="">No project (one-off assessment)</option>' in form
    assert f'<option value="{project}">Invoice checks</option>' in form

    def save(project_id, content):
        return created_id(
            post(
                client,
                "/entries/new",
                kind="Decision",
                stage="Understand",
                project_id=project_id,
                content=content,
            )
        )

    linked = save(project, "Recover missed invoices")
    standalone = save("", "Estimate reporting costs")
    history = client.get(f"/projects/{project}").text
    assert f'href="/entries/{linked}"' in history
    assert f'href="/entries/{standalone}"' not in history
    assert "Invoice checks" in client.get(f"/entries/{linked}").text
    assert "Invoice checks" not in client.get(f"/entries/{standalone}").text


def test_decision_framework_context_and_steps(client):
    path = "/toolkit/opportunities/decision"
    html = client.get(path).text
    assert "Lean, the Theory of Constraints, cost-benefit analysis and product discovery" in html
    assert findall(r'name="step(\d+)"', html) == list("1234567")
    assert (
        path
        in client.get("/search", params={"q": "theory of constraints", "group": "Toolkit"}).text
    )


def test_assessment_guides_are_searchable_and_preserve_answer_keys(client):
    path = "/toolkit/opportunities/assessment"
    html = client.get(path).text
    assert (
        html.index('name="answer1"')
        < html.index("Understand the business before proposing technology")
        < html.index('name="answer2"')
        < html.index('name="answer3"')
        < html.index("Explore eight sources")
        < html.index("Identify opportunities for leverage")
        < html.index('name="answer4"')
    )
    business, value, leverage = findall(r"<tbody>(.*?)</tbody>", html, flags=DOTALL)
    assert findall(r"<td>(.*?)</td>", business) == [
        "How does the organisation make money?",
        "What are its largest costs?",
        "What constrains its growth?",
        "Where does it experience significant losses or errors?",
        "Which decisions have the greatest financial consequences?",
        "What does management want to improve but currently cannot?",
    ]
    assert value.count('<th scope="row">') == 8
    assert findall(r'<th scope="row">(.*?)</th>', leverage) == [
        "Frequency",
        "Reach",
        "Criticality",
        "Scalability",
        "Reusability",
    ]
    assert "Does the benefit grow as the organisation grows?" in leverage
    assert "Identifying missed cross-selling opportunities" in html
    assert "Building reusable components for future projects" in html
    assert findall(r'name="answer(\d+)"', html) == list("1234567")
    for query in (
        "measurable improvement",
        "commercial model",
        "financial consequences",
        "risk reduction",
        "opportunities for leverage",
        "reusability",
        "processes benefit",
    ):
        assert path in client.get("/search", params={"q": query, "group": "Toolkit"}).text


def test_export_titles_and_weekly_prompts(client):
    for note in ("First", "Second"):
        post(client, "/entries/new", content=note, activity_date="2026-04-01")
    post(client, "/week/2026-03-30/intentions", understand="Retries")
    post(client, "/week/2026-03-30/reflection", understand="Idempotence")
    md = client.get("/export/md").text
    for number in (1, 2):
        assert f"### Logbook entry · #{number} · 2026-04-01" in md
    assert "What do I want to understand?** · Retries" in md
    assert "What did I understand better?** · Idempotence" in md


def test_form_size_and_encoding_errors_leave_records_untouched(client):
    url = "/entries/new"
    for size in ("invalid", "0", "1", str(3 * 1024 * 1024 + 1)):
        response = client.post(url, data={"content": "test"}, headers={"Content-Length": size})
        assert response.status_code == 413
        assert response.headers["Cache-Control"] == "no-store"
        assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert client.post(url, json={"content": "test"}).status_code == 415
    assert post(client, url, content="abc\x00def").status_code == 422
    for data in (b"content=%FF", b"field=a&" * 1001):
        response = client.post(
            url, content=data, headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 422
    assert client.get(f"/entries/{2**65}").status_code == 422
    assert export(client)["entries"] == []


def test_form_repeated_fields_and_blank_edits(client):
    ids = [
        created_id(post(client, "/entries/new", content=text)) for text in ("A + B", "£40 & €50")
    ]
    review = created_id(post(client, "/review/new", title="Test", evidence=ids, notes="Draft"))
    assert [row["entry_id"] for row in export(client)["review_evidence"]] == ids
    post(client, f"/review/{review}/edit", title="Test", notes="", evidence=ids[1])
    result = export(client)
    assert result["reviews"][0]["content"]["notes"] == ""
    assert result["review_evidence"] == [{"review_id": review, "entry_id": ids[1]}]


def test_search_pages_keep_exact_totals_and_order_across_batches(client):
    with client.app.state.engine.begin() as db:
        db.execute(
            Entry.__table__.insert(),
            [
                {
                    "content": f"Straße {i}",
                    "activity_date": today(),
                    "created_at": "2026-01-01T00:00:00+00:00",
                }
                for i in range(105)
            ],
        )
    path = "/search?group=Entries&q=STRASSE&page="
    pages = [client.get(path + str(n)).text for n in range(1, 5)]
    assert all("105 results" in html for html in pages)
    assert "Next page" not in pages[-1] and "Previous page" not in pages[0]
    assert findall(r'href="/entries/(\d+)"', "".join(pages)) == list(map(str, range(105, 0, -1)))


def test_week_filter_uses_london_midnight_after_clock_change(client):
    with client.app.state.engine.begin() as db:
        db.execute(
            Investigation.__table__.insert(),
            [
                {"title": "Inside Sunday", "updated_at": "2026-03-29T22:59:59.999999+00:00"},
                {"title": "Inside Monday", "updated_at": "2026-03-29T23:00:00.000000+00:00"},
            ],
        )
    sunday = client.get("/week?day=2026-03-29").text
    monday_page = client.get("/week?day=2026-03-30").text
    assert "Inside Sunday" in sunday and "Inside Monday" not in sunday
    assert "Inside Sunday" not in monday_page and "Inside Monday" in monday_page


def test_edit_keeps_linked_revision_in_its_original_context(client):
    project = created_id(post(client, "/projects/new", name="Test"))
    original = created_id(post(client, "/entries/new", content="Guess", project_id=project))
    revised = created_id(
        post(client, "/entries/new", content="Checked", project_id=project, supersedes_id=original)
    )
    assert post(client, f"/entries/{revised}/edit", content="Edited").status_code == 422
    assert (
        post(client, f"/entries/{revised}/edit", content="Edited", project_id=project).status_code
        == 303
    )
    assert export(client)["entries"][1]["supersedes_id"] == original
