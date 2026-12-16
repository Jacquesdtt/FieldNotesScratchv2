from datetime import date, datetime
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.datastructures import FormData
from starlette.responses import RedirectResponse

from . import domain
from .db import ROOT
from .forms import read_form
from .models import Investigation, Project

templates = Jinja2Templates(directory=ROOT / "app" / "templates")
NOTICES = {
    "example": "Example opened. Its records are marked as fictional.",
    "connected": "Google Calendar connected.",
    "disconnected": "Google Calendar disconnected.",
    "visibility": "Visible calendars updated.",
}


def local_time(value, pattern="%H:%M"):
    return datetime.fromisoformat(value).astimezone(domain.LONDON).strftime(pattern)


templates.env.filters["local_time"] = local_time
templates.env.globals.update(
    questions=domain.QUESTIONS,
    stages=domain.STAGES,
    modes=domain.MODES,
    kinds=domain.KINDS,
    project_fields=domain.PROJECT_FIELDS,
    project_statuses=domain.PROJECT_STATUSES,
    investigation_statuses=domain.INVESTIGATION_STATUSES,
)


def database(request: Request):
    with Session(request.app.state.engine, expire_on_commit=False) as db:
        yield db


DB = Annotated[Session, Depends(database)]
Form = Annotated[FormData, Depends(read_form)]


def page(request, template, *, active="", status_code=200, headers=None, **data):
    hosted = request.app.state.hosted
    notice = request.query_params.get("notice")
    return templates.TemplateResponse(
        request,
        template,
        {
            "active": active,
            "code": status_code,
            "csrf": request.state.csrf,
            "today": domain.today(),
            "notice": ("Saved to your notebook." if hosted else "Saved to this device.")
            if notice == "saved"
            else NOTICES.get(notice),
            "calendar_connected": not hosted and request.app.state.calendar.connected,
            "hosted": hosted,
            **data,
        },
        status_code=status_code,
        headers=headers,
    )


def saved(path):
    return RedirectResponse(f"{path}{'&' if '?' in path else '?'}notice=saved", status_code=303)


def get(db, model, identifier):
    if not 1 <= identifier <= 2**63 - 1:
        raise HTTPException(422, "Select a valid record.")
    row = db.get(model, identifier)
    if not row:
        raise HTTPException(404, "That record could not be found.")
    return row


projects_query = select(Project).order_by(Project.name, Project.id)
investigations_query = select(Investigation).order_by(
    Investigation.updated_at.desc(), Investigation.id.desc()
)


def project_list(db, *criteria):
    return db.execute(
        projects_query.where(*criteria).with_only_columns(Project.id, Project.name, Project.example)
    ).all()


def investigation_list(db, *criteria):
    return db.execute(
        investigations_query.where(*criteria).with_only_columns(
            Investigation.id, Investigation.project_id, Investigation.title, Investigation.example
        )
    ).all()


def edit(row, fields):
    for key, value in fields.items():
        setattr(row, key, value)


def bounded_day(day: date):
    if not 1900 <= day.year <= 9998:
        raise HTTPException(422, "Use a date between 1900 and 9998.")
    return day
