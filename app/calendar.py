import asyncio
import base64
import hashlib
import os
import secrets
import time
from datetime import date, datetime, timedelta
from datetime import time as day_time
from urllib.parse import quote, urlencode, urlsplit

import httpx

from .domain import LONDON

API = "https://www.googleapis.com/calendar/v3"
TOKEN_URL = "https://oauth2.googleapis.com/token"
SCOPES = (
    "https://www.googleapis.com/auth/calendar.calendarlist.readonly",
    "https://www.googleapis.com/auth/calendar.events.readonly",
)


class CalendarError(Exception):
    pass


class GoogleCalendar:
    def __init__(self, *, enabled=True):
        self.client_id = os.getenv("FIELDNOTES_GOOGLE_CLIENT_ID", "")
        self.secret = os.getenv("FIELDNOTES_GOOGLE_CLIENT_SECRET", "")
        self.redirect_uri = os.getenv(
            "FIELDNOTES_GOOGLE_REDIRECT_URI", "http://127.0.0.1:8767/calendar/callback"
        )
        parsed = urlsplit(self.redirect_uri)
        self.configured = bool(
            enabled
            and self.client_id
            and self.secret
            and parsed.scheme == "http"
            and parsed.hostname in {"127.0.0.1", "localhost"}
            and parsed.path == "/calendar/callback"
            and not (parsed.query or parsed.fragment or parsed.username or parsed.password)
        )
        self.pending = {}
        self.tokens = {}
        self.expires = 0.0
        self.visible = set()
        self.lock = asyncio.Lock()

    @property
    def connected(self):
        return bool(self.tokens)

    def authorise(self, browser_token):
        if not self.configured:
            raise CalendarError("Configure a local Google Calendar OAuth client first.")
        now = time.monotonic()
        self.pending = {key: data for key, data in self.pending.items() if now < data[2]}
        state = secrets.token_urlsafe(32)
        verifier = secrets.token_urlsafe(48)
        self.pending[browser_token] = (state, verifier, now + 600)
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        return "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(
            {
                "client_id": self.client_id,
                "redirect_uri": self.redirect_uri,
                "response_type": "code",
                "scope": " ".join(SCOPES),
                "state": state,
                "code_challenge_method": "S256",
                "code_challenge": challenge.decode().rstrip("="),
                "access_type": "offline",
                "prompt": "consent",
            }
        )

    async def finish(self, browser_token, state, code):
        expected, verifier, expires = self.pending.pop(browser_token, ("", "", 0))
        if (
            not expected
            or not secrets.compare_digest(expected.encode(), state.encode())
            or time.monotonic() >= expires
        ):
            raise CalendarError(
                "The calendar connection attempt expired. Start again from Calendar."
            )
        if not code:
            raise CalendarError("Google Calendar access was declined or interrupted.")
        async with self.lock:
            await self.exchange(
                {
                    "code": code,
                    "code_verifier": verifier,
                    "redirect_uri": self.redirect_uri,
                    "grant_type": "authorization_code",
                },
                initial=True,
            )
            self.visible = set()

    async def exchange(self, fields, initial=False):
        try:
            async with httpx.AsyncClient(timeout=4) as client:
                response = await client.post(
                    TOKEN_URL,
                    data={
                        "client_id": self.client_id,
                        "client_secret": self.secret,
                        **fields,
                    },
                )
                response.raise_for_status()
                data = response.json()
            if not data.get("access_token"):
                raise CalendarError("Google did not issue a calendar access token.")
            if initial and "scope" in data and not set(SCOPES).issubset(data["scope"].split()):
                raise CalendarError(
                    "Both read-only calendar permissions are needed to list commitments."
                )
            self.tokens = {**({} if initial else self.tokens), **data}
            self.expires = time.monotonic() + max(0, int(data.get("expires_in", 3600)) - 30)
        except (httpx.HTTPError, ValueError) as error:
            raise CalendarError(
                "Google Calendar authentication failed. Try connecting again."
            ) from error

    async def disconnect(self):
        async with self.lock:
            self.pending.clear()
            old_token = self.tokens.get("refresh_token") or self.tokens.get("access_token")
            self.tokens.clear()
            self.expires = 0
            self.visible = set()
            if old_token:
                try:
                    async with httpx.AsyncClient(timeout=4) as client:
                        response = await client.post(
                            "https://oauth2.googleapis.com/revoke", data={"token": old_token}
                        )
                        response.raise_for_status()
                except httpx.HTTPError as error:
                    raise CalendarError(
                        "Disconnected locally. Google could not confirm permission revocation."
                    ) from error

    async def access_token(self):
        async with self.lock:
            if not self.connected:
                raise CalendarError("Connect Google Calendar to view commitments.")
            if time.monotonic() >= self.expires:
                refresh = self.tokens.get("refresh_token")
                if not refresh:
                    raise CalendarError("Calendar access expired. Connect again.")
                await self.exchange({"refresh_token": refresh, "grant_type": "refresh_token"})
            return self.tokens["access_token"]

    async def pages(self, path, params):
        token = await self.access_token()
        items = []
        try:
            async with httpx.AsyncClient(timeout=4) as client:
                while True:
                    response = await client.get(
                        f"{API}/{path}", params=params, headers={"Authorization": f"Bearer {token}"}
                    )
                    response.raise_for_status()
                    data = response.json()
                    items.extend(data.get("items", []))
                    next_page = data.get("nextPageToken")
                    if not next_page:
                        return items
                    params = {**params, "pageToken": next_page}
        except (httpx.HTTPError, ValueError) as error:
            raise CalendarError(
                "Calendar sync is unavailable. Check the connection or try again."
            ) from error

    async def calendars(self):
        return await self.pages(
            "users/me/calendarList",
            {
                "minAccessRole": "reader",
                "fields": "nextPageToken,items(id,summary,summaryOverride,primary)",
            },
        )

    async def events(self, start, end):
        if not self.visible:
            return []
        calendars = await self.calendars()
        selected = [item for item in calendars if item["id"] in self.visible]
        start_at = datetime.combine(start, day_time.min, tzinfo=LONDON)
        end_at = datetime.combine(end + timedelta(days=1), day_time.min, tzinfo=LONDON)
        params = {
            "timeMin": start_at.isoformat(),
            "timeMax": end_at.isoformat(),
            "singleEvents": "true",
            "timeZone": "Europe/London",
            "orderBy": "startTime",
            "fields": "nextPageToken,items(id,summary,start,end,status)",
        }

        async def events_for(calendar):
            events = await self.pages(f"calendars/{quote(calendar['id'], safe='')}/events", params)
            return [
                event_view(calendar, item, start)
                for item in events
                if item.get("status") != "cancelled" and item.get("start")
            ]

        groups = await asyncio.gather(*(events_for(calendar) for calendar in selected))
        return sorted(
            (event for group in groups for event in group),
            key=lambda event: (event["date"], not event["all_day"], event["time"], event["title"]),
        )


def event_view(calendar, item, first_day):
    start = item["start"]
    time_text = ""
    if "dateTime" in start:
        instant = datetime.fromisoformat(start["dateTime"]).astimezone(LONDON)
        start_day = instant.date()
        time_text = instant.strftime("%H:%M") if start_day >= first_day else "Ongoing"
    else:
        start_day = date.fromisoformat(start["date"])
    key = hashlib.sha256(f"{calendar['id']}\0{item['id']}".encode()).hexdigest()
    return {
        "key": key,
        "date": max(start_day, first_day),
        "time": time_text,
        "all_day": "date" in start,
        "title": (item.get("summary") or "Untitled commitment")[:240],
        "calendar": calendar.get("summaryOverride") or calendar.get("summary") or "Calendar",
    }
