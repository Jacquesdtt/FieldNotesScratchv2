from datetime import date, datetime

from fastapi import HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.responses import RedirectResponse

from .db import ROOT
from .domain import KINDS, LONDON, MODES, PROJECT_FIELDS, QUESTIONS, STAGES, today
from .models import Investigation, Project

templates = Jinja2Templates(directory=ROOT / "app" / "templates")
NOTICES = {
    "example": "Example opened. Its records are marked as fictional.",
    "connected": "Google Calendar connected.",
    "disconnected": "Google Calendar disconnected.",
    "visibility": "Visible calendars updated.",
}


def local_time(value, pattern="%H:%M"):
    return datetime.fromisoformat(value).astimezone(LONDON).strftime(pattern)


templates.env.filters["local_time"] = local_time


def database(request: Request):
    with Session(request.app.state.engine) as db:
        yield db


def page(request, template, *, active="", **data):
    hosted = request.app.state.hosted
    notice = request.query_params.get("notice")
    return templates.TemplateResponse(
        request,
        template,
        {
            "active": active,
            "csrf": request.state.csrf,
            "today": today(),
            "notice": ("Saved to your notebook." if hosted else "Saved to this device.")
            if notice == "saved"
            else NOTICES.get(notice),
            "questions": QUESTIONS,
            "stages": STAGES,
            "modes": MODES,
            "kinds": KINDS,
            "project_fields": PROJECT_FIELDS,
            "calendar_connected": request.app.state.calendar.connected,
            "hosted": hosted,
            **data,
        },
    )


def saved(path):
    return RedirectResponse(f"{path}{'&' if '?' in path else '?'}notice=saved", status_code=303)


def get(db, model, identifier):
    row = db.get(model, identifier)
    if not row:
        raise HTTPException(404, "That record could not be found.")
    return row


def project_list(db):
    return list(db.scalars(select(Project).order_by(Project.name, Project.id)))


def investigation_list(db, project_id=None):
    query = select(Investigation).order_by(Investigation.updated_at.desc(), Investigation.id.desc())
    if project_id:
        query = query.where(Investigation.project_id == project_id)
    return list(db.scalars(query))


def edit(row, fields):
    for key, value in fields.items():
        setattr(row, key, value)


def bounded_day(day: date):
    if not 1900 <= day.year <= 9998:
        raise HTTPException(422, "Use a date between 1900 and 9998.")
    return day
