from datetime import date, datetime, timezone

from sqlalchemy import JSON, Date, ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class Base(DeclarativeBase):
    pass


class Timestamped:
    created_at: Mapped[str] = mapped_column(default=utc_now)
    updated_at: Mapped[str] = mapped_column(default=utc_now, onupdate=utc_now)


class Project(Timestamped, Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(140))
    purpose: Mapped[str] = mapped_column(Text, default="")
    constraints: Mapped[str] = mapped_column(Text, default="")
    responsibilities: Mapped[str] = mapped_column(Text, default="")
    architecture: Mapped[str] = mapped_column(Text, default="")
    references: Mapped[str] = mapped_column(Text, default="")
    notebook: Mapped[str] = mapped_column(String(250), default="")
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(default="Active")
    example: Mapped[bool] = mapped_column(default=False)


class Investigation(Timestamped, Base):
    __tablename__ = "investigations"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(140))
    problem: Mapped[str] = mapped_column(Text, default="")
    project_id: Mapped[int | None] = mapped_column(ForeignKey("projects.id"), index=True)
    guidance: Mapped[str] = mapped_column(default="Guided")
    status: Mapped[str] = mapped_column(default="Open", index=True)
    understanding: Mapped[str] = mapped_column(Text, default="")
    questions: Mapped[str] = mapped_column(Text, default="")
    next_step: Mapped[str] = mapped_column(Text, default="")
    references: Mapped[str] = mapped_column(Text, default="")
    notebook: Mapped[str] = mapped_column(String(250), default="")
    example: Mapped[bool] = mapped_column(default=False)


class Entry(Timestamped, Base):
    __tablename__ = "entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(Text)
    activity_date: Mapped[date] = mapped_column(Date, index=True)
    kind: Mapped[str] = mapped_column(default="")
    project_id: Mapped[int | None] = mapped_column(ForeignKey("projects.id"), index=True)
    investigation_id: Mapped[int | None] = mapped_column(
        ForeignKey("investigations.id"), index=True
    )
    started_investigation_id: Mapped[int | None] = mapped_column(
        ForeignKey("investigations.id"), unique=True, index=True
    )
    question: Mapped[str] = mapped_column(default="")
    stage: Mapped[str] = mapped_column(default="")
    evidence: Mapped[str] = mapped_column(Text, default="")
    notebook: Mapped[str] = mapped_column(String(250), default="")
    supersedes_id: Mapped[int | None] = mapped_column(ForeignKey("entries.id"))
    event_key: Mapped[str | None] = mapped_column(String(64), index=True)
    event_title: Mapped[str] = mapped_column(String(240), default="")
    example: Mapped[bool] = mapped_column(default=False)


class EntryRevision(Base):
    __tablename__ = "entry_revisions"

    id: Mapped[int] = mapped_column(primary_key=True)
    entry_id: Mapped[int] = mapped_column(ForeignKey("entries.id"), index=True)
    replaced_at: Mapped[str] = mapped_column(default=utc_now)
    previous: Mapped[dict] = mapped_column(JSON)


class Week(Timestamped, Base):
    __tablename__ = "weeks"

    start: Mapped[date] = mapped_column(Date, primary_key=True)
    intentions: Mapped[dict] = mapped_column(JSON, default=dict)
    reflection: Mapped[dict] = mapped_column(JSON, default=dict)


class Day(Timestamped, Base):
    __tablename__ = "days"

    date: Mapped[date] = mapped_column(Date, primary_key=True)
    intentions: Mapped[str] = mapped_column(Text, default="")


class Review(Timestamped, Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(140))
    kind: Mapped[str] = mapped_column()
    content: Mapped[dict] = mapped_column(JSON, default=dict)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    project_id: Mapped[int | None] = mapped_column(ForeignKey("projects.id"), index=True)


class ReviewEvidence(Base):
    __tablename__ = "review_evidence"

    review_id: Mapped[int] = mapped_column(ForeignKey("reviews.id"), primary_key=True)
    entry_id: Mapped[int] = mapped_column(ForeignKey("entries.id"), primary_key=True)
