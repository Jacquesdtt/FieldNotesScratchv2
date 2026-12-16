from datetime import date as calendar_date
from itertools import chain
from typing import NamedTuple

from sqlalchemy import select

from .domain import WEEK_SECTIONS, entries_query, london_date
from .models import Investigation, Project, Review, Week
from .toolkit import OPPORTUNITY_TOOLS


class Result(NamedTuple):
    group: str
    title: str
    details: str
    href: str
    date: calendar_date | None = None


def search(db, techniques, *, query, group, start, end, project, investigation, kind):
    """Stream matches in display order, preserving Unicode case folding on both databases."""
    terms = query.casefold().split()

    def matches(*fields):
        if not terms:
            return True
        text = " ".join(fields).casefold()
        return all(term in text for term in terms)

    def in_range(stamp):
        return (not start or stamp >= start) and (not end or stamp <= end)

    def rows(statement):
        return db.scalars(statement.execution_options(yield_per=100))

    if group in ("", "Entries"):
        entries = entries_query(
            start=start, end=end, project=project, investigation=investigation, kind=kind
        )
        for row in rows(entries):
            if matches(
                row.content,
                row.kind,
                row.question,
                row.stage,
                row.evidence,
                row.notebook,
                row.event_title,
            ):
                yield Result(
                    "Entries",
                    row.kind or "Logbook entry",
                    row.content,
                    f"/entries/{row.id}",
                    row.activity_date,
                )
    if kind:
        return

    if group in ("", "Investigations"):
        statement = select(Investigation).order_by(
            Investigation.updated_at.desc(), Investigation.id.desc()
        )
        if project:
            statement = statement.where(Investigation.project_id == project)
        if investigation:
            statement = statement.where(Investigation.id == investigation)
        for row in rows(statement):
            stamp = london_date(row.updated_at)
            if in_range(stamp) and matches(
                row.title,
                row.problem,
                row.understanding,
                row.questions,
                row.next_step,
                row.references,
                row.notebook,
            ):
                yield Result(
                    "Investigations", row.title, row.problem, f"/workbench/{row.id}", stamp
                )
    if investigation:
        return

    if group in ("", "Projects"):
        statement = select(Project).order_by(Project.updated_at.desc(), Project.id.desc())
        if project:
            statement = statement.where(Project.id == project)
        for row in rows(statement):
            stamp = row.start_date or london_date(row.created_at)
            if in_range(stamp) and matches(
                row.name,
                row.purpose,
                row.constraints,
                row.responsibilities,
                row.architecture,
                row.references,
                row.notebook,
            ):
                yield Result("Projects", row.name, row.purpose, f"/projects/{row.id}", stamp)

    if group in ("", "Reviews"):
        statement = select(Review).order_by(Review.updated_at.desc(), Review.id.desc())
        if project:
            statement = statement.where(Review.project_id == project)
        for row in rows(statement):
            stamp = london_date(row.updated_at)
            if in_range(stamp) and matches(row.title, row.kind, *row.content.values()):
                yield Result("Reviews", row.title, row.kind, f"/review/{row.id}", stamp)
        if project:
            return
        for week in rows(select(Week).order_by(Week.start.desc())):
            if not in_range(week.start):
                continue
            for section in WEEK_SECTIONS:
                label = f"Weekly {section}"
                content = " ".join(filter(None, getattr(week, section).values()))
                if content and matches(label, content):
                    yield Result(
                        "Reviews", label, content, f"/week?day={week.start}#{section}", week.start
                    )

    if group in ("", "Toolkit") and not any((start, end, project)):
        for key, tool in OPPORTUNITY_TOOLS.items():
            prompts = (question.prompt for question in tool.questions)
            guide_text = (
                text
                for question in tool.questions
                for guide in question.guides
                for text in (guide.title, guide.introduction, *chain.from_iterable(guide.rows))
            )
            if matches(tool.title, tool.summary, *prompts, *guide_text):
                yield Result("Toolkit", tool.title, tool.summary, f"/toolkit/opportunities/{key}")
        for item in techniques.values():
            if matches(item.title, item.question, item.source):
                yield Result("Toolkit", item.title, item.summary, f"/toolkit/{item.slug}")
