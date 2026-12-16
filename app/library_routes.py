from urllib.parse import urlencode

from fastapi import APIRouter, HTTPException, Request
from sqlalchemy import delete, select
from starlette.responses import JSONResponse, Response

from . import domain, forms
from .exports import export_data, export_markdown
from .models import Entry, Investigation, Project, Review, ReviewEvidence, utc_now
from .retrieval import search
from .toolkit import OPPORTUNITY_TOOLS
from .web import DB, Form, edit, get, investigation_list, page, project_list, saved

router = APIRouter()
PAGE_SIZE = 30
GROUPS = ("Entries", "Investigations", "Projects", "Reviews", "Toolkit")


@router.get("/search")
def search_view(request: Request, db: DB):
    filters = request.query_params
    query = forms.value(filters, "q", 200)
    group = forms.choice(filters, "group", GROUPS)
    kind = forms.choice(filters, "kind", domain.KINDS)
    start, end = forms.date_range(filters).values()
    project = forms.association(db, Project, filters, "project_id")
    investigation = forms.association(db, Investigation, filters, "investigation_id")
    number = forms.record_id(filters, "page") or 1
    offset = (number - 1) * PAGE_SIZE
    results = []
    total = 0
    if any((query, group, kind, start, end, project, investigation)):
        matches = search(
            db,
            request.app.state.techniques,
            query=query,
            group=group,
            start=start,
            end=end,
            project=project.id if project else None,
            investigation=investigation.id if investigation else None,
            kind=kind,
        )
        for total, result in enumerate(matches, 1):
            if offset < total <= offset + PAGE_SIZE:
                results.append(result)
    pagination = {key: item for key, item in filters.items() if key != "page" and item}
    return page(
        request,
        "search.html",
        query=query,
        groups=GROUPS,
        filters=filters,
        total=total,
        results=results,
        projects=project_list(db),
        investigations=investigation_list(db),
        searched=bool(pagination),
        previous="/search?" + urlencode({**pagination, "page": number - 1}) if number > 1 else "",
        following="/search?" + urlencode({**pagination, "page": number + 1})
        if offset + PAGE_SIZE < total
        else "",
    )


@router.get("/toolkit")
def toolkit(request: Request, question: str = ""):
    options = [item[0] for item in domain.QUESTIONS.values()]
    if question and question not in options:
        raise HTTPException(404, "That toolkit group could not be found.")
    return page(
        request,
        "toolkit.html",
        active="toolkit",
        selected=question,
        groups=options,
        techniques=request.app.state.techniques.values(),
    )


@router.get("/toolkit/opportunities/{tool}")
def opportunity_tool(request: Request, tool: str, db: DB):
    if tool not in OPPORTUNITY_TOOLS:
        raise HTTPException(404, "That opportunity tool could not be found.")
    return page(
        request,
        "opportunities.html",
        active="toolkit",
        tools=OPPORTUNITY_TOOLS,
        tool=tool,
        projects=project_list(db) if tool == "assessment" else (),
    )


@router.get("/toolkit/{slug}")
def technique(request: Request, db: DB, slug: str, investigation: int | None = None):
    item = request.app.state.techniques.get(slug)
    if not item:
        raise HTTPException(404, "That technique could not be found.")
    record = get(db, Investigation, investigation) if investigation else None
    return page(request, "technique.html", active="toolkit", technique=item, investigation=record)


@router.get("/review")
def review_index(request: Request, db: DB):
    filters = request.query_params
    start, end = forms.date_range(filters).values()
    project = forms.association(db, Project, filters, "project_id")
    kind = forms.choice(filters, "kind", domain.KINDS)
    evidence = evidence_query(start, end, project.id if project else None, kind=kind)
    reviews = select(Review).order_by(Review.updated_at.desc())
    if project:
        reviews = reviews.where(Review.project_id == project.id)
    if start:
        reviews = reviews.where((Review.end_date >= start) | Review.end_date.is_(None))
    if end:
        reviews = reviews.where((Review.start_date <= end) | Review.start_date.is_(None))
    return page(
        request,
        "review.html",
        active="review",
        reviews=list(db.scalars(reviews)),
        candidates=list(db.scalars(evidence.limit(30))),
        projects=project_list(db),
        filters=filters,
        start=start,
        end=end,
        project=project,
        review_kinds=domain.REVIEW_KINDS,
    )


def evidence_query(start=None, end=None, project=None, kind=None):
    example_projects = select(Project.id).where(Project.example.is_(True))
    example_investigations = select(Investigation.id).where(
        Investigation.example.is_(True) | Investigation.project_id.in_(example_projects)
    )
    return domain.entries_query(start=start, end=end, project=project, kind=kind).where(
        Entry.example.is_(False),
        Entry.investigation_id.is_(None) | ~Entry.investigation_id.in_(example_investigations),
        Entry.project_id.is_(None) | ~Entry.project_id.in_(example_projects),
    )


def review_editor(request, db, row=None):
    filters = request.query_params
    dates = forms.date_range(filters)
    choice = forms.choice(filters, "kind", domain.REVIEW_KINDS)
    project = forms.association(db, Project, filters, "project_id")
    values = {
        "title": row.title if row else "",
        "kind": row.kind if row else (choice or domain.REVIEW_KINDS[0]),
        "project_id": row.project_id if row else (project.id if project else None),
        "start_date": row.start_date if row else dates["start_date"],
        "end_date": row.end_date if row else dates["end_date"],
    }
    included = (
        set(db.scalars(select(ReviewEvidence.entry_id).where(ReviewEvidence.review_id == row.id)))
        if row
        else set()
    )
    if not row and (candidate := forms.association(db, Entry, filters, "entry_id")):
        if db.scalar(evidence_query().where(Entry.id == candidate.id)):
            included.add(candidate.id)
    lookup = forms.value(filters, "find", 200)
    query = evidence_query(
        dates["start_date"] or values["start_date"],
        dates["end_date"] or values["end_date"],
        project.id if project else values["project_id"],
    )
    if lookup:
        query = query.where(Entry.content.icontains(lookup, autoescape=True))
    candidates = list(db.scalars(query.limit(80)))
    chosen = list(db.scalars(domain.entries_query().where(Entry.id.in_(included))))
    evidence = list({item.id: item for item in [*chosen, *candidates]}.values())
    return page(
        request,
        "review_form.html",
        active="review",
        record=row,
        values=values,
        review_kinds=domain.REVIEW_KINDS,
        projects=project_list(db),
        included=included,
        evidence=evidence,
        review_fields=domain.REVIEW_FIELDS,
        content=row.content if row else {},
    )


@router.get("/review/new")
def review_new(request: Request, db: DB):
    return review_editor(request, db)


def write_review(db, form, row):
    edit(row, forms.review_fields(db, form))
    keys = ("notes", *domain.REVIEW_FIELDS.get(row.kind, {}))
    # Keep earlier answers available if the review type is changed temporarily.
    row.content = {
        **(row.content or {}),
        **{key: forms.value(form, key) for key in keys if key in form},
    }
    row.updated_at = utc_now()
    requested = {
        forms.record_id({"evidence": item}, "evidence") for item in form.getlist("evidence")
    }
    if requested:
        found = set(
            db.scalars(evidence_query().where(Entry.id.in_(requested)).with_only_columns(Entry.id))
        )
        if found != requested:
            forms.invalid("One of the selected evidence records is unavailable.")
    db.add(row)
    db.flush()
    db.execute(delete(ReviewEvidence).where(ReviewEvidence.review_id == row.id))
    db.add_all([ReviewEvidence(review_id=row.id, entry_id=key) for key in requested])
    db.commit()
    return saved(f"/review/{row.id}")


@router.post("/review/new")
def review_create(db: DB, form: Form):
    return write_review(db, form, Review())


@router.get("/review/{identifier}")
def review_detail(request: Request, db: DB, identifier: int):
    row = get(db, Review, identifier)
    linked = select(ReviewEvidence.entry_id).where(ReviewEvidence.review_id == identifier)
    evidence = list(db.scalars(domain.entries_query().where(Entry.id.in_(linked))))
    investigation_ids = {
        key for item in evidence if (key := item.investigation_id or item.started_investigation_id)
    }
    return page(
        request,
        "review_detail.html",
        active="review",
        review=row,
        project=db.get(Project, row.project_id) if row.project_id else None,
        fields={"notes": "Review notes", **domain.RETROSPECTIVE, **domain.LEARNING_PROGRESS},
        evidence=evidence,
        practice_investigation=(
            next(iter(investigation_ids))
            if row.kind == "Learning progress" and len(investigation_ids) == 1
            else None
        ),
    )


@router.get("/review/{identifier}/edit")
def review_edit(request: Request, db: DB, identifier: int):
    return review_editor(request, db, get(db, Review, identifier))


@router.post("/review/{identifier}/edit")
def review_update(db: DB, form: Form, identifier: int):
    return write_review(db, form, get(db, Review, identifier))


@router.get("/export/{format}")
def export(db: DB, format: str):
    if format not in ("json", "md"):
        raise HTTPException(404, "Choose Markdown or JSON.")
    data = export_data(db)
    headers = {"Content-Disposition": f'attachment; filename="fieldnotes.{format}"'}
    if format == "json":
        return JSONResponse(data, headers=headers)
    return Response(export_markdown(data), media_type="text/markdown", headers=headers)
