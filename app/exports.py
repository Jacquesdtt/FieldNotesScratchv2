from sqlalchemy import select

from .domain import (
    LEARNING_PROGRESS,
    PROJECT_FIELDS,
    RETROSPECTIVE,
    WEEK_SECTIONS,
    row_data,
)
from .models import Day, Entry, EntryRevision, Investigation, Project, Review, ReviewEvidence, Week

COLLECTIONS = (
    ("projects", Project, ("name", "Project")),
    ("investigations", Investigation, ("title", "Investigation")),
    ("entries", Entry, ("", "Logbook entry")),
    ("entry_revisions", EntryRevision, ("", "Entry revision")),
    ("days", Day, ("date", "Day")),
    ("weeks", Week, ("start", "Week of")),
    ("reviews", Review, ("title", "Review")),
    ("review_evidence", ReviewEvidence, ("", "Review evidence")),
)
LABELS = {
    **PROJECT_FIELDS,
    **RETROSPECTIVE,
    **LEARNING_PROGRESS,
    "notes": "Review notes",
}
REFERENCES = {
    "project_id": "project",
    "investigation_id": "investigation",
    "started_investigation_id": "investigation",
    "supersedes_id": "entry",
    "entry_id": "entry",
    "review_id": "review",
}


def export_data(db):
    connection = db.connection()
    if connection.dialect.name == "postgresql":
        connection.exec_driver_sql("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
    else:
        connection.exec_driver_sql("BEGIN")
    data = {"schema_version": 1, "timezone": "Europe/London"}
    for name, model, _ in COLLECTIONS:
        order = model.__table__.primary_key.columns
        data[name] = [row_data(row) for row in db.scalars(select(model).order_by(*order))]
    return data


def escape_markdown(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def markdown_rows(record, excluded=(), labels=LABELS):
    result = []
    for key, value in record.items():
        if key in excluded or value in ("", None, False, {}):
            continue
        label = labels.get(key, key.replace("_", " ").capitalize())
        if isinstance(value, dict):
            prompts = WEEK_SECTIONS.get(key, LABELS)
            result.extend([f"**{label}**", "", *markdown_rows(value, labels=prompts)])
        elif key in REFERENCES:
            result.append(f"**{label}** · [{value}](#{REFERENCES[key]}-{value})")
        elif isinstance(value, str) and "\n" in value:
            result.extend([f"**{label}**", "", escape_markdown(value), ""])
        else:
            result.append(f"**{label}** · {escape_markdown(str(value))}  ")
    return result


def export_markdown(data):
    result = ["# Fieldnotes", "", "Activity dates use Europe/London. Timestamps use UTC.", ""]
    for name, _, (title_key, label) in COLLECTIONS:
        result.extend([f"## {name.replace('_', ' ').capitalize()}", ""])
        for record in data[name]:
            identifier = record.get("id")
            if identifier and name in ("projects", "investigations", "entries", "reviews"):
                anchor = {"entries": "entry"}.get(name, name.removesuffix("s"))
                result.append(f'<a id="{anchor}-{identifier}"></a>')
            title = (
                f"#{identifier} · {record['activity_date']}"
                if name == "entries"
                else record.get(title_key, "")
            )
            result.extend(
                [
                    f"### {label}{' · ' + escape_markdown(title) if title else ''}",
                    "",
                    *markdown_rows(record, (title_key,)),
                    "",
                ]
            )
    return "\n".join(result)
