from dataclasses import dataclass
from pathlib import Path

from markdown_it import MarkdownIt


@dataclass(frozen=True)
class AssessmentGuide:
    title: str
    introduction: str
    headings: tuple[str, str]
    rows: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class AssessmentQuestion:
    number: int  # Also identifies the answer in existing browser drafts.
    prompt: str
    guides: tuple[AssessmentGuide, ...] = ()


@dataclass(frozen=True)
class OpportunityTool:
    label: str
    title: str
    summary: str
    questions: tuple[AssessmentQuestion, ...] = ()


BUSINESS_MODEL = AssessmentGuide(
    "Understand the business before proposing technology",
    "As a consultant, develop the habit of understanding the commercial model "
    "of every organisation you work with.",
    ("Business area", "Question to ask"),
    (
        ("Revenue", "How does the organisation make money?"),
        ("Costs", "What are its largest costs?"),
        ("Growth", "What constrains its growth?"),
        ("Losses and errors", "Where does it experience significant losses or errors?"),
        (
            "Key decisions",
            "Which decisions have the greatest financial consequences?",
        ),
        (
            "Management priorities",
            "What does management want to improve but currently cannot?",
        ),
    ),
)

SOURCES_OF_VALUE = AssessmentGuide(
    "Explore eight sources of value",
    "Consider benefits beyond direct revenue. Count each benefit only once.",
    ("Source of value", "Example"),
    (
        ("Revenue generation", "Identifying missed cross-selling opportunities"),
        ("Cost reduction", "Automating expensive legacy migrations"),
        ("Risk reduction", "Preventing incorrect financial calculations"),
        ("Increased capacity", "Allowing consultants to deliver more projects"),
        ("Faster delivery", "Reducing time from client request to production"),
        ("Quality improvement", "Detecting data discrepancies before publication"),
        (
            "Capability expansion",
            "Providing services previously too expensive to offer",
        ),
        ("Strategic leverage", "Building reusable components for future projects"),
    ),
)

LEVERAGE = AssessmentGuide(
    "Identify opportunities for leverage",
    "Estimate how widely the benefits could extend.",
    ("Property", "Question to ask"),
    (
        ("Frequency", "How often is this task performed?"),
        ("Reach", "How many people or processes benefit?"),
        ("Criticality", "What happens if this task is performed incorrectly?"),
        ("Scalability", "Does the benefit grow as the organisation grows?"),
        ("Reusability", "Can this capability solve other problems?"),
    ),
)

OPPORTUNITY_TOOLS = {
    "assessment": OpportunityTool(
        "Assessment",
        "Engineering opportunity assessment",
        "Answer only the questions that affect your decision.",
        (
            AssessmentQuestion(1, "What problem are you solving, and for whom?", (BUSINESS_MODEL,)),
            AssessmentQuestion(2, "What happens if nothing changes?"),
            AssessmentQuestion(
                3, "What measurable improvement do you expect?", (SOURCES_OF_VALUE, LEVERAGE)
            ),
            AssessmentQuestion(4, "What is the simplest workable change?"),
            AssessmentQuestion(5, "What will it cost to build and maintain?"),
            AssessmentQuestion(6, "How does it compare with the best alternative?"),
            AssessmentQuestion(7, "How and when will you check the result?"),
        ),
    ),
    "decision": OpportunityTool(
        "Decision framework",
        "Automation decision framework",
        "Before starting, check whether you can remove or simplify the task. "
        "This framework combines Lean, the Theory of Constraints, cost-benefit analysis "
        "and product discovery.",
    ),
    "matrix": OpportunityTool(
        "Value–effort matrix",
        "Value–effort matrix",
        "Compare opportunities by business value and implementation effort.",
    ),
    "roi": OpportunityTool(
        "ROI calculator",
        "Automation ROI calculator",
        "Estimate time saved, first-year net value and payback in months.",
    ),
}


@dataclass(frozen=True)
class Technique:
    slug: str
    reference: str
    title: str
    question: str
    summary: str
    source: str
    html: str
    template: str


def load_techniques() -> dict[str, Technique]:
    paths = list(Path(__file__).with_name("techniques").glob("*.md"))
    card_links = {path.name: f"/toolkit/{path.stem}" for path in paths}
    renderer = MarkdownIt("commonmark", {"html": False})

    def render_card_link(renderer, tokens, index, options, env):
        token = tokens[index]
        if target := card_links.get(token.attrGet("href")):
            token.attrSet("href", target)
        return renderer.renderToken(tokens, index, options, env)

    renderer.add_render_rule("link_open", render_card_link)
    result = {}
    for path in paths:
        reference, title, question, body = path.read_text(encoding="utf-8").split("\n\n", 3)
        summary = body.split("\n\n", 1)[0].removeprefix("*").removesuffix("*")
        template = body.partition("\n## Template\n")[2].partition("\n## Further study\n")[0].strip()
        labels = (line.removeprefix("- ") for line in template.splitlines() if line.strip())
        template = "\n".join(label[0].upper() + label[1:] + ":" for label in labels)
        result[path.stem] = Technique(
            path.stem,
            reference,
            title.removeprefix("# "),
            question.removeprefix("<!-- Question: ").removesuffix(" -->"),
            summary,
            body,
            renderer.render(body),
            template,
        )
    return dict(sorted(result.items(), key=lambda item: item[1].reference))
