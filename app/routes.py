from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session
from starlette.datastructures import FormData
from starlette.responses import RedirectResponse

from . import forms
from .domain import (
    INTENTIONS,
    PRACTICE_STEPS,
    QUESTIONS,
    REFLECTION,
    entries_query,
    monday,
    row_data,
    today,
)
from .example import get_or_create_example
from .models import Day, Entry, EntryRevision, Investigation, Project, Review, Week, utc_now
from .web import bounded_day, database, edit, get, investigation_list, page, project_list, saved

router = APIRouter()
DB = Annotated[Session, Depends(database)]
Form = Annotated[FormData, Depends(forms.read_form)]


@router.get("/")
def home(request: Request, db: DB):
    day = today()
    week = db.get(Week, monday(day))
    return page(
        request,
        "today.html",
        active="today",
        daily=db.get(Day, day),
        week=week,
        intention_labels=INTENTIONS,
        investigations=[item for item in investigation_list(db) if item.status == "Open"][:6],
        entries=list(db.scalars(entries_query(start=day, end=day).limit(12))),
    )


@router.post("/day")
def save_day(db: DB, form: Form):
    day = today()
    intentions = forms.value(form, "intentions")
    db.execute(
        insert(Day)
        .values(date=day, intentions=intentions)
        .on_conflict_do_update(
            index_elements=[Day.date], set_={"intentions": intentions, "updated_at": utc_now()}
        )
    )
    db.commit()
    return saved("/")


@router.get("/week")
def week_view(request: Request, db: DB, day: date | None = None):
    start = monday(bounded_day(day or today()))
    end = start + timedelta(days=6)
    return page(
        request,
        "week.html",
        active="week",
        start=start,
        end=end,
        record=db.get(Week, start),
        intentions=INTENTIONS,
        reflection=REFLECTION,
        previous=start - timedelta(days=7),
        following=start + timedelta(days=7),
        entries=list(db.scalars(entries_query(start=start, end=end))),
        projects=[project for project in project_list(db) if project.status == "Active"],
        investigations=[
            item
            for item in investigation_list(db)
            if start <= request.app.state.to_london_date(item.updated_at) <= end
        ],
    )


@router.post("/week/{start}/{section}")
def save_week(start: date, section: str, db: DB, form: Form):
    if monday(bounded_day(start)) != start or section not in ("intentions", "reflection"):
        raise HTTPException(404, "That section could not be found.")
    labels = INTENTIONS if section == "intentions" else REFLECTION
    content = {key: forms.value(form, key) for key in labels}
    db.execute(
        insert(Week)
        .values(start=start, **{section: content})
        .on_conflict_do_update(
            index_elements=[Week.start], set_={section: content, "updated_at": utc_now()}
        )
    )
    db.commit()
    return RedirectResponse(f"/week?day={start}&notice=saved#{section}", status_code=303)


@router.get("/projects")
def projects(request: Request, db: DB):
    return page(request, "projects.html", active="projects", projects=project_list(db))


@router.get("/projects/new")
def project_new(request: Request):
    return page(request, "project_form.html", active="projects", project=None)


@router.post("/projects/new")
def project_create(db: DB, form: Form):
    row = Project(**forms.project_fields(form))
    db.add(row)
    db.commit()
    return saved(f"/projects/{row.id}")


@router.get("/projects/{identifier}")
def project_detail(request: Request, db: DB, identifier: int):
    row = get(db, Project, identifier)
    project_investigations = investigation_list(db, identifier)
    history = [
        (entry.activity_date, entry.created_at, "entry", entry)
        for entry in db.scalars(entries_query(project=identifier))
    ]
    history.extend(
        (request.app.state.to_london_date(item.created_at), item.created_at, "investigation", item)
        for item in project_investigations
    )
    history.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return page(
        request,
        "project.html",
        active="projects",
        project=row,
        investigations=project_investigations,
        history=history,
        retrospectives=list(
            db.scalars(
                select(Review)
                .where(Review.project_id == identifier, Review.kind == "Project retrospective")
                .order_by(Review.updated_at.desc())
            )
        ),
    )


@router.get("/projects/{identifier}/edit")
def project_edit(request: Request, db: DB, identifier: int):
    return page(
        request, "project_form.html", active="projects", project=get(db, Project, identifier)
    )


@router.post("/projects/{identifier}/edit")
def project_update(db: DB, identifier: int, form: Form):
    row = get(db, Project, identifier)
    edit(row, forms.project_fields(form))
    db.commit()
    return saved(f"/projects/{row.id}")


@router.get("/workbench")
def workbench(request: Request, db: DB):
    return page(
        request, "workbench.html", active="workbench", investigations=investigation_list(db)
    )


@router.post("/workbench/example")
def example(db: DB, form: Form):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    row = get_or_create_example(db)
    db.commit()
    return RedirectResponse(f"/workbench/{row.id}?notice=example", status_code=303)


def investigation_source(db, identifier):
    entry = get(db, Entry, identifier)
    if entry.started_investigation_id:
        return entry
    project = db.get(Project, entry.project_id) if entry.project_id else None
    if entry.investigation_id or entry.example or (project and project.example):
        forms.invalid("Start an investigation from a standalone personal logbook entry.")
    return entry


@router.get("/workbench/new")
def investigation_new(
    request: Request, db: DB, project: int | None = None, entry_id: int | None = None
):
    source = investigation_source(db, entry_id) if entry_id is not None else None
    if source and source.started_investigation_id:
        return RedirectResponse(f"/workbench/{source.started_investigation_id}", status_code=303)
    if source and project is None:
        project = source.project_id
    if project:
        get(db, Project, project)
    return page(
        request,
        "investigation_form.html",
        active="workbench",
        record=None,
        projects=project_list(db),
        chosen_project=project,
        source_entry=source,
        suggested_title=" ".join(source.content.split())[:140] if source else "",
    )


@router.post("/workbench/new")
def investigation_create(db: DB, form: Form):
    source_id = forms.record_id(form, "source_entry_id")
    source = None
    if source_id:
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")
        source = investigation_source(db, source_id)
        if source.started_investigation_id:
            return RedirectResponse(
                f"/workbench/{source.started_investigation_id}", status_code=303
            )
    row = Investigation(**forms.investigation_fields(db, form))
    db.add(row)
    if source:
        db.flush()
        source.started_investigation_id = row.id
    db.commit()
    return saved(f"/workbench/{row.id}")


@router.get("/workbench/{identifier}")
def investigation_detail(request: Request, db: DB, identifier: int, question: str = "understand"):
    row = get(db, Investigation, identifier)
    if question not in QUESTIONS:
        raise HTTPException(404, "That engineering question could not be found.")
    toolkit = request.app.state.techniques.values()
    return page(
        request,
        "investigation.html",
        active="workbench",
        record=row,
        selected=question,
        prompt=QUESTIONS[question],
        suggestions=[item for item in toolkit if item.question == QUESTIONS[question][0]],
        practice_steps=PRACTICE_STEPS,
        source_entry=db.scalar(select(Entry).where(Entry.started_investigation_id == identifier)),
        entries=list(db.scalars(entries_query(investigation=identifier))),
        project=db.get(Project, row.project_id) if row.project_id else None,
    )


@router.get("/workbench/{identifier}/edit")
def investigation_edit(request: Request, db: DB, identifier: int):
    row = get(db, Investigation, identifier)
    return page(
        request,
        "investigation_form.html",
        active="workbench",
        record=row,
        projects=project_list(db),
        chosen_project=row.project_id,
    )


@router.post("/workbench/{identifier}/edit")
def investigation_update(db: DB, identifier: int, form: Form):
    row = get(db, Investigation, identifier)
    edit(row, forms.investigation_fields(db, form))
    db.commit()
    return saved(f"/workbench/{row.id}")


@router.post("/workbench/{identifier}/settings")
def investigation_settings(db: DB, identifier: int, form: Form):
    row = get(db, Investigation, identifier)
    row.guidance = forms.choice(
        form, "guidance", ("Guided", "Structured", "Independent"), row.guidance
    )
    row.status = forms.choice(form, "status", ("Open", "Paused", "Closed"), row.status)
    question = forms.choice(form, "question", QUESTIONS, "understand")
    db.commit()
    return saved(f"/workbench/{row.id}?question={question}")


@router.get("/logbook")
def logbook(request: Request, db: DB, before: date | None = None, offset: int = 0):
    if offset < 0 or offset > 1_000_000:
        raise HTTPException(422, "Use a valid logbook page.")
    rows = list(db.scalars(entries_query(end=before).offset(offset).limit(51)))
    return page(
        request,
        "logbook.html",
        active="logbook",
        entries=rows[:50],
        offset=offset,
        more=len(rows) > 50,
        before=before,
    )


@router.get("/entries/new")
def entry_new(
    request: Request,
    db: DB,
    investigation: int | None = None,
    project: int | None = None,
    supersedes: int | None = None,
    technique: str = "",
    question: str = "",
    event: str = "",
    title: str = "",
    draft: str = "",
    practice: str = "",
):
    practice = forms.choice({"practice": practice}, "practice", PRACTICE_STEPS)
    step = PRACTICE_STEPS.get(practice)
    if step and (not investigation or supersedes):
        forms.invalid("Choose an investigation before recording a practice note.")
    previous = get(db, Entry, supersedes) if supersedes else None
    if previous:
        investigation, project, question = (
            previous.investigation_id,
            previous.project_id,
            previous.question,
        )
    if event:
        forms.value({"title": title}, "title", 240, required=True)
        if len(event) != 64 or any(char not in "0123456789abcdef" for char in event):
            raise HTTPException(422, "The calendar event reference is invalid.")
    if investigation:
        get(db, Investigation, investigation)
    if project:
        get(db, Project, project)
    source = request.app.state.techniques.get(technique)
    if step:
        draft_key = f"practice-{investigation}-{practice}"
    elif draft == "quick":
        draft_key = "capture-today"
    else:
        context_key = (investigation, project, supersedes, source.slug if source else None, event)
        draft_key = "new-entry-" + "-".join(str(value or "") for value in context_key)
    defaults = {
        "activity_date": today(),
        "content": source.template if source else "",
        "kind": step[1]
        if step
        else ("Hypothesis" if previous and previous.kind == "Hypothesis" else ""),
        "investigation_id": investigation,
        "project_id": project,
        "question": step[2] if step else question,
        "supersedes_id": supersedes,
        "event_key": event,
        "event_title": title,
    }
    return page(
        request,
        "entry_form.html",
        active="logbook",
        entry=None,
        values=defaults,
        projects=project_list(db),
        investigations=investigation_list(db),
        source=source,
        previous=previous,
        draft_key=draft_key,
        practice_step=step,
    )


@router.post("/entries/new")
def entry_create(db: DB, form: Form):
    fields = forms.entry_fields(db, form)
    event = forms.value(form, "event_key", 64)
    if event and (len(event) != 64 or any(char not in "0123456789abcdef" for char in event)):
        raise HTTPException(422, "The calendar event reference is invalid.")
    event_title = forms.value(form, "event_title", 240, required=bool(event)) if event else ""
    row = Entry(**fields, event_key=event or None, event_title=event_title)
    db.add(row)
    db.commit()
    origin = form.get("origin")
    if origin == "today":
        return saved("/")
    if origin == "logbook":
        return saved("/logbook")
    if origin == "workbench" and row.investigation_id:
        return saved(f"/workbench/{row.investigation_id}?question={row.question or 'understand'}")
    return saved(f"/entries/{row.id}")


@router.get("/entries/{identifier}")
def entry_detail(request: Request, db: DB, identifier: int):
    row = get(db, Entry, identifier)
    investigation = db.get(Investigation, row.investigation_id) if row.investigation_id else None
    project_id = investigation.project_id if investigation else row.project_id
    return page(
        request,
        "entry.html",
        active="logbook",
        entry=row,
        investigation=investigation,
        project=db.get(Project, project_id) if project_id else None,
        revisions=list(
            db.scalars(
                select(EntryRevision)
                .where(EntryRevision.entry_id == identifier)
                .order_by(EntryRevision.id.desc())
            )
        ),
        successors=list(db.scalars(entries_query().where(Entry.supersedes_id == identifier))),
    )


@router.get("/entries/{identifier}/edit")
def entry_edit(request: Request, db: DB, identifier: int):
    row = get(db, Entry, identifier)
    return page(
        request,
        "entry_form.html",
        active="logbook",
        entry=row,
        values=row_data(row),
        projects=project_list(db),
        investigations=investigation_list(db),
        source=None,
        previous=db.get(Entry, row.supersedes_id) if row.supersedes_id else None,
        draft_key=f"edit-entry-{row.id}",
    )


@router.post("/entries/{identifier}/edit")
def entry_update(db: DB, identifier: int, form: Form):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    row = get(db, Entry, identifier)
    fields = forms.entry_fields(db, form, row)
    if form.get("unlink_event") == "yes":
        fields.update(event_key=None, event_title="")
    if any(getattr(row, key) != value for key, value in fields.items()):
        db.add(EntryRevision(entry_id=row.id, previous=row_data(row)))
        edit(row, fields)
        db.commit()
    return saved(f"/entries/{row.id}")
