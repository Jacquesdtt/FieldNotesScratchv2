import secrets
from datetime import date

from fastapi import HTTPException, Request
from starlette.datastructures import FormData
from starlette.exceptions import HTTPException as StarletteHTTPException

from .domain import KINDS, MODES, PROJECT_FIELDS, QUESTIONS, REVIEW_KINDS, STAGES, today
from .models import Entry, Investigation, Project


def invalid(message):
    raise HTTPException(422, message)


async def read_form(request: Request) -> FormData:
    if request.headers.get("content-type", "").split(";")[0] != "application/x-www-form-urlencoded":
        raise HTTPException(415, "Use a Fieldnotes form to make changes.")
    try:
        form = await request.form(max_fields=1000)
    except StarletteHTTPException as error:
        raise HTTPException(422, "This form could not be read.") from error
    token = str(form.get("csrf", ""))
    expected = request.cookies.get("fieldnotes_csrf", "")
    if not expected or not secrets.compare_digest(token.encode(), expected.encode()):
        raise HTTPException(403, "Your session has changed. Reload the page and try again.")
    return form


def value(form, key, limit=16000, *, required=False):
    text = str(form.get(key, "")).strip()
    if required and not text:
        invalid(f"{key.replace('_', ' ').capitalize()} is required.")
    if len(text) > limit:
        invalid(f"{key.replace('_', ' ').capitalize()} must be at most {limit:,} characters.")
    return text


def choice(form, key, options, default=""):
    result = value(form, key, 80) or default
    if result and result not in options:
        invalid(f"Select a valid {key.replace('_', ' ')}.")
    return result


def day_value(form, key, default=None):
    raw = value(form, key, 10)
    if not raw:
        return default
    try:
        parsed = date.fromisoformat(raw)
    except ValueError:
        invalid("Enter a valid date.")
    if not 1900 <= parsed.year <= 9998 or parsed.isoformat() != raw:
        invalid("Enter a valid date between 1900 and 9998.")
    return parsed


def date_range(form):
    start = day_value(form, "start_date")
    end = day_value(form, "end_date")
    if start and end and end < start:
        invalid("The end date must be on or after the start date.")
    return {"start_date": start, "end_date": end}


def record_id(form, key):
    raw = value(form, key, 14)
    if not raw:
        return None
    if not raw.isascii() or not raw.isdecimal() or int(raw) < 1:
        invalid("Select a valid record.")
    return int(raw)


def association(db, model, form, key):
    identifier = record_id(form, key)
    if identifier is None:
        return None
    row = db.get(model, identifier)
    if not row:
        invalid("The selected record is unavailable.")
    return row


def project_fields(form):
    return {
        "name": value(form, "name", 140, required=True),
        "status": choice(form, "status", ("Active", "Paused", "Completed", "Archived"), "Active"),
        "notebook": value(form, "notebook", 250),
        **date_range(form),
        **{key: value(form, key) for key in PROJECT_FIELDS},
    }


def investigation_fields(db, form):
    project = association(db, Project, form, "project_id")
    return {
        "title": value(form, "title", 140, required=True),
        "project_id": project.id if project else None,
        "guidance": choice(form, "guidance", MODES, "Guided"),
        "status": choice(form, "status", ("Open", "Paused", "Closed"), "Open"),
        "notebook": value(form, "notebook", 250),
        **{
            key: value(form, key)
            for key in ("problem", "understanding", "questions", "next_step", "references")
        },
    }


def entry_fields(db, form, existing=None):
    investigation = association(db, Investigation, form, "investigation_id")
    project = association(db, Project, form, "project_id")
    previous = association(db, Entry, form, "supersedes_id")
    if investigation and project and investigation.project_id != project.id:
        invalid("Use the investigation's project or leave the project blank to inherit it.")
    if existing and previous and previous.id != existing.supersedes_id:
        invalid("Create a new entry to revise an earlier hypothesis.")
    if previous and (
        previous.investigation_id != (investigation.id if investigation else None)
        or previous.project_id != (project.id if project and not investigation else None)
    ):
        invalid("Keep the same project and investigation when revising an earlier entry.")
    return {
        "content": value(form, "content", required=True),
        "project_id": project.id if project and not investigation else None,
        "investigation_id": investigation.id if investigation else None,
        "kind": choice(form, "kind", KINDS),
        "question": choice(form, "question", QUESTIONS),
        "stage": choice(form, "stage", STAGES),
        "activity_date": day_value(form, "activity_date", today()),
        "evidence": value(form, "evidence"),
        "notebook": value(form, "notebook", 250),
        "supersedes_id": previous.id
        if previous
        else (existing.supersedes_id if existing else None),
    }


def review_fields(db, form):
    project = association(db, Project, form, "project_id")
    kind = choice(form, "kind", REVIEW_KINDS, REVIEW_KINDS[0])
    return {
        "title": value(form, "title", 140, required=True),
        "kind": kind,
        "project_id": project.id if project else None,
        **date_range(form),
    }
