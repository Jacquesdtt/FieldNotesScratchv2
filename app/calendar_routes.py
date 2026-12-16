from datetime import date, timedelta
from urllib.parse import urlencode

from fastapi import APIRouter, HTTPException, Request
from starlette.responses import RedirectResponse

from .calendar import CalendarError
from .domain import entries_query
from .models import Entry
from .web import DB, Form, bounded_day, page

router = APIRouter()


@router.get("/calendar")
async def calendar_settings(request: Request, message: str = ""):
    provider = request.app.state.calendar
    if provider is None:
        return page(request, "calendar.html")
    calendars, error = [], ""
    if provider.connected:
        try:
            calendars = await provider.calendars()
        except CalendarError as exc:
            error = str(exc)
    return page(
        request,
        "calendar.html",
        configured=provider.configured,
        calendars=calendars,
        visible=provider.visible,
        error=error or message,
        redirect_uri=provider.redirect_uri,
    )


@router.post("/calendar/connect")
async def connect(request: Request, form: Form):
    try:
        location = request.app.state.calendar.authorise(request.state.csrf)
    except CalendarError as exc:
        raise HTTPException(400, str(exc)) from exc
    return RedirectResponse(location, status_code=303)


@router.get("/calendar/callback")
async def callback(request: Request, state: str = "", code: str = ""):
    try:
        await request.app.state.calendar.finish(request.state.csrf, state, code)
    except CalendarError as error:
        return RedirectResponse("/calendar?" + urlencode({"message": str(error)}), status_code=303)
    return RedirectResponse("/calendar?notice=connected", status_code=303)


@router.post("/calendar/disconnect")
async def disconnect(request: Request, form: Form):
    try:
        await request.app.state.calendar.disconnect()
    except CalendarError as error:
        return await calendar_settings(request, str(error))
    return RedirectResponse("/calendar?notice=disconnected", status_code=303)


@router.post("/calendar/visibility")
async def visibility(request: Request, form: Form):
    provider = request.app.state.calendar
    try:
        calendars = await provider.calendars()
    except CalendarError as error:
        return await calendar_settings(request, str(error))
    allowed = {calendar["id"] for calendar in calendars}
    provider.visible = set(form.getlist("calendars")) & allowed
    return RedirectResponse("/calendar?notice=visibility", status_code=303)


@router.get("/calendar/commitments")
async def commitments(request: Request, db: DB, start: date, end: date):
    bounded_day(start)
    bounded_day(end)
    if not start <= end <= start + timedelta(days=6):
        raise HTTPException(422, "Select a day or a week of commitments.")
    provider = request.app.state.calendar
    events, error = [], ""
    if provider.connected:
        try:
            events = await provider.events(start, end)
        except CalendarError as exc:
            error = str(exc)
    keys = {event["key"] for event in events}
    notes = {}
    if keys:
        for entry in db.scalars(entries_query().where(Entry.event_key.in_(keys))):
            notes.setdefault(entry.event_key, []).append(entry)
    return page(
        request,
        "_commitments.html",
        events=events,
        calendar_error=error,
        calendars_selected=bool(provider.visible),
        notes=notes,
    )
