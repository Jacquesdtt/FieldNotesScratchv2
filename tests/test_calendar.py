from datetime import date
from urllib.parse import parse_qs, urlsplit

import httpx
from fastapi.testclient import TestClient

from app import calendar
from app.main import create_app


def test_google_read_only_flow_and_failure(monkeypatch, tmp_path):
    monkeypatch.setenv("FIELDNOTES_GOOGLE_CLIENT_ID", "local-test-client")
    monkeypatch.setenv("FIELDNOTES_GOOGLE_CLIENT_SECRET", "local-test-secret")
    google_calls = []
    fail_events = False

    def google(request):
        google_calls.append((request.method, request.url.path, request.url.params))
        if request.url.path == "/token":
            fields = parse_qs(request.content.decode())
            assert fields["code"] == ["mock-code"]
            assert fields["code_verifier"]
            return httpx.Response(200, json={"access_token": "mock-token", "expires_in": 3600})
        if request.url.path == "/revoke":
            return httpx.Response(200)
        assert request.headers["Authorization"] == "Bearer mock-token"
        if request.url.path.endswith("/calendarList"):
            return httpx.Response(
                200,
                json={
                    "items": [
                        {"id": "main", "summary": "Primary", "primary": True},
                        {"id": "team", "summary": "Team"},
                    ]
                },
            )
        if fail_events:
            return httpx.Response(503)
        assert "/calendars/team/events" in request.url.path
        assert request.url.params["singleEvents"] == "true"
        assert request.url.params["timeMin"] == "2026-03-29T00:00:00+00:00"
        assert request.url.params["timeMax"] == "2026-03-30T00:00:00+01:00"
        return httpx.Response(
            200,
            json={
                "items": [
                    {
                        "id": "events-1",
                        "summary": "Pipeline review",
                        "start": {"dateTime": "2026-03-29T12:00:00+00:00"},
                    },
                    {"id": "events-2", "summary": "Learning day", "start": {"date": "2026-03-29"}},
                    {"id": "events-3", "status": "cancelled", "start": {"date": "2026-03-29"}},
                ]
            },
        )

    async_client = httpx.AsyncClient
    monkeypatch.setattr(
        calendar.httpx,
        "AsyncClient",
        lambda **kwargs: async_client(
            transport=httpx.MockTransport(google),
            **kwargs,
        ),
    )
    app = create_app(tmp_path / "calendar.sqlite3")
    with TestClient(app, base_url="http://127.0.0.1:8767") as client:
        assert "Disconnected" in client.get("/calendar").text
        assert not google_calls
        token = client.cookies["fieldnotes_csrf"]
        auth = client.post("/calendar/connect", data={"csrf": token}, follow_redirects=False)
        args = parse_qs(urlsplit(auth.headers["location"]).query)
        assert set(args["scope"][0].split()) == set(calendar.SCOPES)
        assert args["code_challenge_method"] == ["S256"]
        assert (
            "Connected"
            in client.get(
                "/calendar/callback", params={"state": args["state"][0], "code": "mock-code"}
            ).text
        )
        dates = {"start": date(2026, 3, 29), "end": date(2026, 3, 29)}
        calls_before_commitments = len(google_calls)
        assert "Choose personal calendars" in client.get("/calendar/commitments", params=dates).text
        assert len(google_calls) == calls_before_commitments
        client.post("/calendar/visibility", data={"csrf": token, "calendars": "team"})
        result = client.get("/calendar/commitments", params=dates)
        assert "Pipeline review" in result.text and "13:00" in result.text
        assert "Learning day" in result.text and "All day" in result.text
        event = calendar.event_view(
            {"id": "team"},
            {
                "id": "events-1",
                "start": {"date": "2026-03-29"},
            },
            date(2026, 3, 29),
        )
        client.post(
            "/entries/new",
            data={
                "csrf": token,
                "content": "Discussed rerun evidence",
                "event_key": event["key"],
                "event_title": "Pipeline review",
            },
        )
        assert "Note #1" in client.get("/calendar/commitments", params=dates).text
        fail_events = True
        assert (
            "Calendar sync is unavailable" in client.get("/calendar/commitments", params=dates).text
        )
        assert "Quick capture" in client.get("/").text
        client.post("/calendar/disconnect", data={"csrf": token})
        assert not app.state.calendar.connected
        assert all(
            method == "GET" for method, path, _ in google_calls if path.startswith("/calendar")
        )


def test_callback_requires_matching_browser_state(monkeypatch, tmp_path):
    monkeypatch.setenv("FIELDNOTES_GOOGLE_CLIENT_ID", "local-test-client")
    monkeypatch.setenv("FIELDNOTES_GOOGLE_CLIENT_SECRET", "local-test-secret")
    app = create_app(tmp_path / "calendar.sqlite3")
    with TestClient(app, base_url="http://127.0.0.1:8767") as client:
        client.get("/calendar")
        client.post(
            "/calendar/connect",
            data={"csrf": client.cookies["fieldnotes_csrf"]},
            follow_redirects=False,
        )
        response = client.get(
            "/calendar/callback", params={"state": "wrong", "code": "do-not-exchange"}
        )
        assert "attempt expired" in response.text
        assert not app.state.calendar.connected


def test_hosted_workspace_only_exposes_calendar_help(tmp_path, monkeypatch):
    from app import main
    from app.db import open_database

    def hosted_database(path, *, postgres_url):
        assert postgres_url == "test-database"
        return open_database(tmp_path / "hosted.sqlite3")

    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.setenv("VERCEL_ENV", "preview")
    monkeypatch.setenv("VERCEL_URL", "preview.example.org")
    monkeypatch.setenv("DATABASE_URL", "test-database")
    monkeypatch.setattr(main, "open_database", hosted_database)
    with TestClient(create_app(), base_url="https://preview.example.org") as client:
        home = client.get("/")
        assert "Hosted workspace" in home.text and "Calendar settings" not in home.text
        assert "Secure" in home.headers["set-cookie"]
        assert "available in the local workspace" in client.get("/calendar").text
        assert client.get("/calendar/callback").status_code == 404
        assert client.post("/calendar/connect").status_code == 404
        assert client.get("/calendar/commitments").status_code == 404
