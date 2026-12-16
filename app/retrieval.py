from datetime import date as calendar_date
from typing import NamedTuple

from sqlalchemy import select

from .domain import entries_query
from .models import Investigation, Project, Review, Week
from .toolkit import OPPORTUNITY_TOOLS


class Result(NamedTuple):
    group: str
    title: str
    details: str
    href: str
    date: calendar_date | None = None


def matches(query, *fields):
    haystack = " ".join(str(field or "") for field in fields).casefold()
    return all(term in haystack for term in query.casefold().split())


def search(db, techniques, to_date, query, group, start, end, project, investigation, kind):
    result = []
    if group in ("", "Entries"):
        rows = db.scalars(
            entries_query(
                start=start, end=end, project=project, investigation=investigation, kind=kind
            )
        )
        for row in rows:
            if matches(
                query,
                row.content,
                row.kind,
                row.question,
                row.stage,
                row.evidence,
                row.notebook,
                row.event_title,
            ):
                result.append(
                    Result(
                        "Entries",
                        row.kind or "Logbook entry",
                        row.content,
                        f"/entries/{row.id}",
                        row.activity_date,
                    )
                )
    if kind:
        return result
    if group in ("", "Investigations"):
        for row in db.scalars(select(Investigation).order_by(Investigation.updated_at.desc())):
            stamp = to_date(row.updated_at)
            if project and row.project_id != project or investigation and row.id != investigation:
                continue
            if in_range(stamp, start, end) and matches(
                query,
                row.title,
                row.problem,
                row.understanding,
                row.questions,
                row.next_step,
                row.references,
                row.notebook,
            ):
                result.append(
                    Result("Investigations", row.title, row.problem, f"/workbench/{row.id}", stamp)
                )
    if investigation:
        return result
    if group in ("", "Projects"):
        for row in db.scalars(select(Project).order_by(Project.updated_at.desc())):
            stamp = row.start_date or to_date(row.created_at)
            if (
                (not project or row.id == project)
                and in_range(stamp, start, end)
                and matches(
                    query,
                    row.name,
                    row.purpose,
                    row.constraints,
                    row.responsibilities,
                    row.architecture,
                    row.references,
                    row.notebook,
                )
            ):
                result.append(
                    Result("Projects", row.name, row.purpose, f"/projects/{row.id}", stamp)
                )
    if group in ("", "Reviews"):
        for row in db.scalars(select(Review).order_by(Review.updated_at.desc())):
            stamp = to_date(row.updated_at)
            if (
                (not project or row.project_id == project)
                and in_range(stamp, start, end)
                and matches(query, row.title, row.kind, *row.content.values())
            ):
                result.append(Result("Reviews", row.title, row.kind, f"/review/{row.id}", stamp))
        if not project:
            for week in db.scalars(select(Week).order_by(Week.start.desc())):
                if not in_range(week.start, start, end):
                    continue
                for section, label in (
                    ("intentions", "Weekly intentions"),
                    ("reflection", "Weekly reflection"),
                ):
                    content = " ".join(filter(None, getattr(week, section).values()))
                    if content and matches(query, label, content):
                        result.append(
                            Result(
                                "Reviews",
                                label,
                                content,
                                f"/week?day={week.start}#{section}",
                                week.start,
                            )
                        )
    if group in ("", "Toolkit") and not any((start, end, project)):
        for key, tool in OPPORTUNITY_TOOLS.items():
            if matches(query, tool.title, tool.summary):
                result.append(
                    Result("Toolkit", tool.title, tool.summary, f"/toolkit/opportunities/{key}")
                )
        for item in techniques.values():
            if matches(query, item.title, item.question, item.source):
                result.append(Result("Toolkit", item.title, item.summary, f"/toolkit/{item.slug}"))
    return result


def in_range(stamp, start, end):
    return (not start or stamp >= start) and (not end or stamp <= end)
