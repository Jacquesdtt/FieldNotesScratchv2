from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import or_, select

from .models import Entry, Investigation

LONDON = ZoneInfo("Europe/London")
STAGES = ("Understand", "Design", "Implement", "Verify", "Review", "Deliver", "Reflect")
PROJECT_STATUSES = ("Active", "Paused", "Completed", "Archived")
INVESTIGATION_STATUSES = ("Open", "Paused", "Closed")
MODES = ("Guided", "Structured", "Independent")
KINDS = (
    "Observation",
    "Hypothesis",
    "Investigation",
    "Experiment",
    "Technical discovery",
    "Decision",
    "Challenge",
    "Verification",
    "Feedback",
    "Achievement",
    "Question",
    "Reflection",
)
REVIEW_KINDS = (
    "Monthly review",
    "Learning progress",
    "Mentor preparation",
    "Probation preparation",
    "Project retrospective",
    "Interview preparation",
    "Technical presentation",
    "Weekly reflection",
)
INTENTIONS = {
    "focus": "What matters this week?",
    "deliver": "What do I want to practise?",
    "understand": "What do I want to understand?",
    "resolve": "What questions do I want to resolve?",
    "approach": "What professional habit do I want to practise?",
    "anticipate": "What am I looking forward to?",
}
REFLECTION = {
    "accomplish": "What did I accomplish?",
    "learn": "What did I learn?",
    "challenge": "What challenged me?",
    "understand": "What did I understand better?",
    "feedback": "What general lesson can I take from feedback?",
    "enjoy": "What did I enjoy?",
    "unresolved": "What remains unresolved?",
    "change": "What could I approach differently?",
}
WEEK_SECTIONS = {"intentions": INTENTIONS, "reflection": REFLECTION}
PROJECT_FIELDS = {
    "purpose": "Learning goal or project purpose",
    "constraints": "Assumptions and constraints",
    "responsibilities": "My contribution or practice focus",
    "architecture": "Design and tools",
    "references": "Public references",
}
RETROSPECTIVE = {
    "problem": "Initial problem",
    "solution": "How the solution evolved",
    "decisions": "Significant technical decisions",
    "challenges": "Challenges and failed approaches",
    "contributions": "My contributions",
    "verification": "Verification",
    "outcomes": "Outcomes",
    "lessons": "Lessons",
    "limitations": "Remaining limitations",
}
LEARNING_PROGRESS = {
    "demonstrates": "What does the linked example demonstrate?",
    "practice_gap": "What still needs practice?",
    "next_practice": "What would I try again with one assumption changed?",
}
REVIEW_FIELDS = {
    "Project retrospective": RETROSPECTIVE,
    "Learning progress": LEARNING_PROGRESS,
}
PRACTICE_STEPS = {
    "predict": (
        "Record a prediction",
        "Hypothesis",
        "design",
        "Before running the test, write what you expect and why. Use the paper notebook field if you desk-checked it by hand.",
    ),
    "test": (
        "Record the results",
        "Verification",
        "verify",
        "Describe the invented inputs or public example you tested, what happened and how it compared with your prediction.",
    ),
    "reflect": (
        "Record the lesson",
        "Reflection",
        "learn",
        "What changed your mind? What does the result support, and what would you try next?",
    ),
}
QUESTIONS = {
    "understand": (
        "Understand",
        "What is happening, and why?",
        (
            "What question am I trying to answer?",
            "What did I expect, and what happened?",
            "Which parts of the system are involved?",
            "What do I know from direct observation?",
            "What am I assuming?",
            "What remains unknown?",
        ),
        "Start with the rerun. Compare source key counts with target counts before deciding where duplicates originate.",
    ),
    "design": (
        "Design",
        "How could we solve this?",
        (
            "Which approaches could work?",
            "Which constraints matter?",
            "What trade-offs distinguish the options?",
            "What is the simplest suitable approach?",
            "What behaviour do I predict?",
            "What small test could distinguish the options?",
        ),
        "Compare deleting and rebuilding a partition with upserting by transaction key. Check which option supports late arrivals and safe retries.",
    ),
    "anticipate": (
        "Anticipate",
        "What could go wrong?",
        (
            "Which assumptions might be false?",
            "What edge cases and unexpected inputs matter?",
            "What happens if a component fails partway?",
            "What are the security implications?",
            "How would I detect or mitigate failure?",
        ),
        "Imagine two updates for the same key, a late record, and a crash before publishing. Describe what the target would contain after each retry.",
    ),
    "verify": (
        "Verify",
        "How do we know it works?",
        (
            "What outcome do I expect?",
            "What did I actually observe?",
            "How do the results compare with the prediction?",
            "What did I test?",
            "What evidence supports my conclusion?",
            "What remains unverified?",
        ),
        "Predict the row count and keys after two identical runs. Then compare both counts and key sets after each run and record the fixture and results.",
    ),
    "learn": (
        "Learn",
        "What can we take forward?",
        (
            "How has my understanding changed?",
            "Which assumptions were incorrect?",
            "What worked or failed?",
            "What would I do differently?",
            "What lesson can I apply elsewhere?",
            "What remains unresolved?",
        ),
        "Capture the broader lesson from the test. A successful first run establishes that ingestion works once. Retry behaviour requires separate evidence.",
    ),
}


def today() -> date:
    return datetime.now(LONDON).date()


def london_date(timestamp: str) -> date:
    return datetime.fromisoformat(timestamp).astimezone(LONDON).date()


def london_midnight(day: date) -> datetime:
    return datetime.combine(day, time.min, tzinfo=LONDON)


def utc_boundary(day: date) -> str:
    # Match the fixed-width UTC timestamps stored by utc_now().
    return london_midnight(day).astimezone(UTC).isoformat(timespec="microseconds")


def monday(day: date) -> date:
    return day - timedelta(days=day.weekday())


def entries_query(*, start=None, end=None, project=None, investigation=None, kind=None):
    query = select(Entry)
    if start:
        query = query.where(Entry.activity_date >= start)
    if end:
        query = query.where(Entry.activity_date <= end)
    if project:
        project_investigations = select(Investigation.id).where(Investigation.project_id == project)
        query = query.where(
            or_(Entry.project_id == project, Entry.investigation_id.in_(project_investigations))
        )
    if investigation:
        query = query.where(Entry.investigation_id == investigation)
    if kind:
        query = query.where(Entry.kind == kind)
    return query.order_by(Entry.activity_date.desc(), Entry.created_at.desc(), Entry.id.desc())


def row_data(row):
    result = {}
    for column in row.__table__.columns:
        value = getattr(row, column.name)
        result[column.name] = value.isoformat() if isinstance(value, date) else value
    return result
