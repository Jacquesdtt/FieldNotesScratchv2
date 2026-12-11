This specification consolidates Fieldnotes into a single product vision, incorporating your engineering workflow, the five fundamental questions, cognitive apprenticeship, professional development and calendar integration.

The central design decision is that **Fieldnotes should be an opinionated engineering instrument that gradually develops the user's independence**, rather than a passive note-taking application.

# Fieldnotes

## Product Requirements Specification

**Version:** 1.0\
**Product type:** Personal engineering workbench\
**Initial audience:** Junior software, data and AI engineers\
**Status:** Proposed

---

# 1. Product vision

Fieldnotes is a personal engineering workbench for developing independent engineering judgement. It links questions, experiments, evidence and reflection using personal work, public sources and synthetic examples. Workplace experience can suggest a topic for independent study. Employer and client materials stay in approved environments, including internal information that remains confidential after names are removed.

It combines:

- An engineering logbook.
- A guided reasoning workspace.
- An engineering reference library.
- A professional development journal.
- Optional planning with a personal calendar.

Unlike conventional note-taking or productivity applications, Fieldnotes provides deliberate cognitive scaffolding to help inexperienced engineers develop professional working habits through practical experience.

As the engineer becomes more capable, the level of guidance can gradually decrease.

## North star

The objective is not to become someone who knows hundreds of engineering techniques. It is to become someone who can approach unfamiliar problems systematically, confidently and independently.

## Product philosophy

**Minimal administration. Structured thinking. Maximum continuity of understanding.**

---

# 2. Problem statement

Junior engineers face several interconnected challenges:

- Unfamiliar problems can feel overwhelming without an established approach.
- Engineering techniques are numerous and difficult to recall at the appropriate moment.
- The temptation to begin implementation before understanding the problem.
- Increasing reliance on AI-generated solutions without sufficient independent reasoning.
- Technical discoveries and decisions are frequently lost or forgotten.
- Conventional project documentation captures final solutions but often omits the process of reaching them.
- Professional development evidence is reconstructed retrospectively rather than recorded contemporaneously.
- Planning, learning, technical documentation and reflection are fragmented across multiple applications.

Existing tools address individual parts of this problem but rarely provide an integrated environment for developing engineering judgement.

Fieldnotes addresses these challenges through guided personal investigations and reflection grounded in evidence from independent practice.

---

# 3. Product objectives

## 3.1 Engineering reasoning

Help engineers:

- Understand problems before attempting solutions.
- Identify assumptions and uncertainties.
- Consider alternative explanations and approaches.
- Anticipate potential failures.
- Establish evidence of correctness.
- Develop transferable engineering judgement.

## 3.2 Engineering practice

Support a repeatable but adaptable engineering workflow covering understanding, design, implementation, verification, review, delivery and reflection.

## 3.3 Knowledge retention

Preserve the evolution of technical understanding, including:

- Initial hypotheses.
- Investigations.
- Failed approaches.
- Discoveries.
- Decisions and their rationale.
- Verification evidence.
- Remaining uncertainties.
- Lessons.

## 3.4 Professional development

Maintain accurate, evidence-based records that support:

- Mentor meetings.
- Probation reviews.
- Performance discussions.
- Technical presentations.
- Project retrospectives.
- Interview preparation.
- Long-term career development.

## 3.5 Deliberate working

Connect weekly learning intentions, daily practice and personal commitments.

## 3.6 Independence

Gradually develop the engineer's ability to perform structured reasoning without relying on the application, templates or AI assistance.

---

# 4. Target user

The initial user is an early-career data and AI engineer working on enterprise technology projects.

They possess foundational technical knowledge but are developing experience in:

- Understanding unfamiliar production systems.
- Software engineering.
- Architecture.
- Technical decision-making.
- Testing and verification.
- Production reliability.
- Communication.
- Independent problem-solving.

They want to develop genuine competence and craftsmanship while avoiding excessive administrative work, intellectual dependence on AI and unnecessary productivity pressure.

Fieldnotes should initially be designed for this specific user rather than attempting to satisfy every engineering discipline.

---

# 5. Foundational engineering frameworks

Fieldnotes incorporates four complementary frameworks.

These should remain conceptually distinct.

## 5.1 The Five Fundamental Engineering Questions

**Purpose: how to think.**

| Principle  | Fundamental question        |
| ---------- | --------------------------- |
| Understand | What is happening, and why? |
| Design     | How could we solve this?    |
| Anticipate | What could go wrong?        |
| Verify     | How do we know it works?    |
| Learn      | What can we take forward?   |

These questions form the primary intellectual framework of Fieldnotes.

They should be visible and accessible throughout engineering investigations.

## 5.2 Engineering workflow

**Purpose: how to work.**

Understand → Design → Implement → Verify → Review → Deliver → Reflect

The workflow provides a practical structure for undertaking engineering activities.

It must not be implemented as a rigid, sequential approval process. Engineers should be able to revisit stages as their understanding evolves.

Anticipating failure is a cross-cutting responsibility throughout the workflow.

## 5.3 Engineering feedback loop

**Purpose: how to establish understanding through evidence.**

Predict → Observe → Compare → Verify → Review

The engineer should be encouraged to:

1. Predict expected behaviour before execution.
2. Observe actual behaviour.
3. Compare results with expectations.
4. Verify conclusions through appropriate evidence.
5. Review and refine their mental model.

This is particularly important when working with AI-generated code and unfamiliar systems.

## 5.4 Professional development cycle

**Purpose: how to preserve and consolidate experience.**

Intend → Experience → Capture → Reflect → Remember

This framework connects the engineer's intentions, daily experiences, technical records and professional development.

---

# 6. Pedagogical model

Fieldnotes should be informed by cognitive apprenticeship and instructional scaffolding.

The application should make sound engineering reasoning visible and encourage its repeated practice.

## 6.1 Modelling

Provide concise worked examples demonstrating how an experienced engineer might approach a problem.

Examples should explain reasoning, not merely present completed solutions.

## 6.2 Coaching

Provide constructive prompts that encourage the engineer to identify assumptions, explore alternatives and seek evidence.

## 6.3 Scaffolding

Supply structured questions, investigation templates and engineering workflows that support inexperienced users.

## 6.4 Articulation

Encourage engineers to explain:

- What they understand.
- What they are trying to achieve.
- Why they selected an approach.
- How they established correctness.
- What they remain uncertain about.

## 6.5 Reflection

Help users review their original reasoning against observations, outcomes and feedback.

## 6.6 Exploration

Encourage increasingly independent investigation and problem-solving.

## 6.7 Progressive independence

Provide three adjustable guidance modes.

### Guided

Detailed questions, suggested techniques, examples and structured prompts.

Intended for unfamiliar or complex engineering problems.

### Structured

The fundamental questions and workflow remain visible, but detailed guidance is reduced.

Intended for problems where the engineer has some relevant experience.

### Independent

A minimally structured engineering logbook with reference material available on demand.

Intended for familiar work or situations where the engineer already knows how to proceed.

Guidance modes must not represent formal levels of seniority. Users should be able to change modes according to the problem.

Do not automatically infer competence from application activity or impose a fixed progression schedule.

---

# 7. Human–computer interaction principles

## 7.1 Cognitive scaffolding

The application should actively encourage good engineering habits rather than merely accommodate existing behaviour.

Repeated interaction should help internalise professional engineering practices.

## 7.2 Constructive friction

Distinguish unnecessary administrative friction from valuable intellectual effort.

Remove friction from:

- Capturing observations.
- Retrieving previous work.
- Organising information.
- Finding engineering techniques.
- Formatting documentation.

Preserve intellectual effort in:

- Understanding problems.
- Forming hypotheses.
- Comparing solutions.
- Exercising judgement.
- Verifying correctness.
- Reflecting on experience.

## 7.3 Capture before categorisation

Allow questions and observations to be recorded immediately. Project selection, tags and entry classification are optional. Prompt for a question the user can explore independently. A standalone logbook entry can start an investigation that links back to the original.

Additional context can be added afterwards.

## 7.4 Progressive disclosure

Reveal detailed guidance, templates and technical reference material when relevant.

Avoid presenting every available feature simultaneously.

## 7.5 Continuity of context

Allow users to return to an investigation and quickly recover:

- The problem.
- Their previous understanding.
- Recent discoveries.
- Decisions.
- Remaining questions.
- Explicitly recorded next steps.

## 7.6 Recognition over recall

Make relevant engineering techniques visible when needed rather than requiring users to memorise them.

## 7.7 User agency

The engineer remains responsible for reasoning, decisions and verification.

Templates and AI suggestions must remain advisory.

## 7.8 Calm interaction

Avoid unnecessary notifications, urgency indicators, gamification, productivity scores and engagement-maximising mechanisms.

## 7.9 Visibility and reversibility

Clearly communicate:

- Whether changes have been saved.
- Whether integrations are available.
- What information has been modified.
- Whether AI assistance is active.
- How actions can be reversed or recovered.

## 7.10 Proportional rigour

The level of engineering analysis should reflect the complexity, uncertainty and consequences of the problem.

A routine task should not require the same documentation as a consequential architectural decision.

---

# 8. Hybrid engineering environment

Fieldnotes forms part of a broader engineering environment.

## Paper notebook

Used for:

- Weekly intentions.
- Independent reasoning.
- Problem decomposition.
- Handwritten calculations.
- Architecture sketches.
- Desk checking.
- Personal reflection.

Fieldnotes should support optional references to notebook identifiers and page numbers.

It should not require the user to digitise every handwritten note.

## Calendar

Used for:

- Meetings.
- Commitments.
- Deadlines.
- Planning rituals.
- Reflection rituals.
- Professional development activities.

The calendar remains the authoritative source for scheduling.

## Engineering tools

Existing tools remain responsible for implementation and delivery, including:

- IDE and terminal.
- Debugger.
- Jupyter notebooks.
- SQL environments.
- Git.
- Testing frameworks.
- Excalidraw.
- CI/CD.
- Monitoring and observability platforms.
- Corporate task management systems.

Fieldnotes should complement these tools through references and contextual documentation, not duplicate their functionality.

## Fieldnotes

Used for structured reasoning, investigations, knowledge retention and professional reflection.

---

# 9. Information architecture

The application should initially contain five primary navigation areas.

| Area     | Responsibility                                          |
| -------- | ------------------------------------------------------- |
| Today    | Orientation, commitments and quick capture              |
| Week     | Intentions, planning and reflection                     |
| Projects | Personal or public projects, investigations and their history |
| Toolkit  | Engineering frameworks, techniques and templates        |
| Review   | Professional development and knowledge consolidation    |

The engineering Workbench should be accessible globally and within individual projects.

The Logbook should be the underlying chronological record rather than an entirely separate information store.

Global search and quick capture should be accessible throughout the application.

---

# 10. Functional requirements

## 10.1 Today

Provide an immediate overview of the working day.

Display:

- Current date.
- Daily intentions.
- Relevant weekly objectives.
- Calendar commitments, when connected.
- Active investigations.
- Explicitly recorded next steps.
- Today's logbook entries.

### Quick capture

Provide a prominent input for recording observations, questions, discoveries and decisions.

Requirements:

- Content is the only mandatory user-entered field.
- Automatically record the creation timestamp.
- Allow optional association with an existing project or investigation.
- Allow editing and categorisation afterwards.
- Minimise the steps between opening the application and saving an entry.
- Preserve unsaved content where practicable.

Quick capture should remain usable without AI or calendar connectivity.

## 10.2 Week

Provide a weekly planning and reflection workspace.

### Weekly intentions

Offer optional prompts:

- What matters this week?
- What do I want to practise?
- What do I want to understand?
- What questions do I want to resolve?
- What professional habit do I want to practise?
- What am I looking forward to?

### Weekly overview

Display:

- Calendar commitments.
- Active projects.
- Recent investigations.
- Chronological journal entries.
- Current intentions.

### Weekly reflection

Offer optional prompts:

- What did I accomplish?
- What did I learn?
- What challenged me?
- What did I understand better?
- What general lesson can I take from feedback?
- What did I enjoy?
- What remains unresolved?
- What could I approach differently?

Weekly intentions should be adjustable rather than treated as fixed performance obligations.

## 10.3 Projects

Group investigations from personal experiments, public examples or open-source work.

### Project overview

Include:

- Project name.
- Learning goal or project purpose.
- Assumptions and constraints.
- Start and end dates.
- Status.
- My contribution or practice focus.
- Design and tools.
- Public references.

### Project history

Display associated:

- Investigations.
- Logbook entries.
- Technical discoveries.
- Decisions.
- Experiments.
- Verification evidence.
- Feedback.
- Outcomes.

The chronological history must be derived from the underlying records rather than manually duplicated.

### Project retrospective

Provide a structured review of:

- Initial problem.
- Evolution of the solution.
- Significant technical decisions.
- Challenges and failed approaches.
- Personal contributions.
- Verification.
- Outcomes.
- Lessons.
- Remaining limitations.

## 10.4 Engineering Workbench

The Workbench is the central reasoning environment.

Allow users to create an investigation independently or within a project.

Each investigation should contain:

- Title.
- Problem statement.
- Optional project association.
- Guidance mode.
- Status.
- Creation timestamp.
- Chronological history.
- Relevant references.
- Current understanding.
- Remaining questions.

### Understand

Present the question:

**What is happening, and why?**

Suggested prompts:

- What question am I trying to answer?
- What is the expected behaviour?
- What is the actual behaviour?
- Which components are involved?
- What do I already know?
- What am I assuming?
- What remains unknown?

### Design

Present the question:

**How could we solve this?**

Suggested prompts:

- What alternatives exist?
- What constraints must be respected?
- What are the trade-offs?
- What is the simplest suitable approach?
- What behaviour do I predict?
- How could I test this approach incrementally?

### Anticipate

Present the question:

**What could go wrong?**

Suggested prompts:

- Which assumptions might be incorrect?
- What edge cases exist?
- How could components fail?
- What are the security implications?
- What happens under unexpected inputs?
- How could failure be detected or mitigated?

### Verify

Present the question:

**How do we know it works?**

Suggested prompts:

- What behaviour is expected?
- What observations have I made?
- How do observations compare with predictions?
- What tests have I performed?
- What evidence supports the conclusion?
- What has not yet been verified?

### Learn

Present the question:

**What can we take forward?**

Suggested prompts:

- How has my understanding changed?
- Which assumptions were incorrect?
- What approaches worked or failed?
- What would I do differently?
- What transferable lesson have I learnt?
- What remains unresolved?

### Workbench behaviour

- Allow non-linear movement between questions.
- Preserve earlier hypotheses and observations.
- Support multiple iterations of an investigation.
- Associate entries with optional workflow stages.
- Allow users to change guidance mode.
- Suggest relevant engineering techniques.
- In Guided and Structured modes, provide separate notes for a prediction, the results and the lesson. Support desk checking on paper and a later run with one assumption changed.
- Support closing, reopening and revisiting investigations.
- Do not require every field to be completed.

The Workbench must support thinking rather than behave like a compulsory questionnaire.

## 10.5 Engineering logbook

Maintain a chronological record of engineering activities.

Suggested entry types:

- Observation.
- Hypothesis.
- Investigation.
- Experiment.
- Technical discovery.
- Decision.
- Challenge.
- Verification.
- Feedback.
- Achievement.
- Question.
- Reflection.

Classification should remain optional.

Each record should preserve:

- Original creation timestamp.
- Activity date.
- Modification timestamp.
- Entry content.
- Optional project association.
- Optional investigation association.
- Optional engineering workflow stage.
- Optional evidence references.
- Optional notebook references.

Where a hypothesis is superseded, encourage recording the revised understanding as a new linked entry rather than silently replacing the original.

Support corrections and editing without losing the chronological meaning of the record.

## 10.6 Engineering toolkit

Provide a curated reference library organised around the five fundamental questions.

Each technique should explain:

- What it is.
- What problem it addresses.
- When to use it.
- When it is unnecessary.
- How to apply it.
- A concise worked example.
- An optional reusable template.
- References for further study.

Initial techniques:

| Technique                    | Primary application                  |
| ---------------------------- | ------------------------------------ |
| System context diagram       | Understanding system boundaries      |
| Data flow diagram            | Understanding information movement   |
| Sequence diagram             | Understanding component interactions |
| Desk checking                | Predicting implementation behaviour  |
| Assumptions register         | Identifying uncertainty              |
| Engineering spike            | Resolving technical uncertainty      |
| Trade study                  | Comparing alternatives               |
| Architecture decision record | Preserving significant decisions     |
| Failure mode analysis        | Anticipating failure                 |
| Engineering experiment       | Testing hypotheses                   |
| Verification plan            | Establishing correctness             |
| Root cause analysis          | Investigating failures               |
| Retrospective                | Consolidating experience             |

The toolkit should function as an instrument cabinet: techniques are retrieved when needed rather than studied indiscriminately.

Initially, implement techniques as curated Markdown documents and optional templates.

## 10.7 Review

Provide date-range and project-based review capabilities.

Support:

- Weekly reflection.
- Learning progress. Link a personal example to a learning goal, describe what it demonstrates under the test conditions, and record what still needs practice and what to try next.
- Monthly professional review.
- Mentor preparation.
- Probation preparation.
- Project retrospectives.
- Interview preparation.
- Technical presentation preparation.

Allow retrieval of examples demonstrating:

- Independent reasoning.
- Technical judgement.
- Problem-solving.
- Engineering rigour.
- Communication.
- Collaboration.
- Learning.
- Reliability.
- Contributions and outcomes.

Professional evidence must remain traceable to original records.

Do not invent achievements, impact metrics or personal contributions.

## 10.8 Search and retrieval

Provide simple search across:

- Projects.
- Investigations.
- Logbook entries.
- Reviews.
- Engineering techniques.

Support filtering by date, project, investigation and entry type.

Prioritise ordinary full-text search before introducing semantic retrieval or embeddings.

## 10.9 Calendar integration

Provide optional read-only integration for personal calendars. Begin with zero calendars selected each time an account connects.

Requirements:

- Display daily and weekly commitments.
- Allow selection of visible calendars.
- Support optional links between personal events and notes. Explain that a linked event title is saved on the note and included in exports.
- Request minimum necessary permissions.
- Clearly communicate authentication or synchronisation failures.
- Remain usable when calendar connectivity is unavailable.

Do not implement a replacement calendar or automatically modify the user's schedule.

## 10.10 Data ownership

Support complete export in:

- Human-readable Markdown.
- Structured JSON.

Exports should preserve dates, content, relationships and relevant references.

Provide documented backup and recovery procedures.

The user's knowledge must remain accessible independently of Fieldnotes.

---

# 11. Example user journey

## Scenario: investigating duplicate pipeline records

An engineer discovers that a data pipeline produces duplicate records when rerun.

### Orientation

The engineer reviews the day's commitments and opens the relevant project.

### Understand

The Workbench encourages them to establish expected and actual behaviour.

They record their initial hypothesis that the source system contains duplicate transactions.

### Investigate

The engineer independently examines source and target records using SQL.

They discover that the source identifiers are unique.

A timestamped observation is added to the investigation.

### Design

The engineer considers alternative approaches and decides to investigate idempotent merge logic.

A decision entry records the rationale.

### Anticipate

The engineer considers duplicate keys, late-arriving records, conflicting updates and partial failures.

### Implement

The engineer modifies the pipeline using existing development tools.

### Verify

The engineer predicts that repeated execution should leave the target unchanged.

They execute representative tests and record the observed results.

### Review

The engineer examines maintainability, error handling and outstanding risks.

### Learn

The engineer records the transferable lesson:

Successful initial execution does not establish retry safety.

### Professional consolidation

The investigation becomes part of the project history and can later support mentor discussions, technical presentations and interviews.

Fieldnotes has supported the reasoning process and preserved its evolution without becoming responsible for implementing the pipeline.

---

# 12. Optional AI intelligence layer

AI is not a dependency of the core application.

Introduce AI only where it demonstrates meaningful improvements in reasoning, retrieval or administrative efficiency.

## 12.1 Engineering coach

Help the engineer develop independent reasoning by:

- Asking them to explain their current understanding.
- Challenging assumptions.
- Identifying alternative explanations.
- Suggesting relevant techniques.
- Encouraging appropriate verification.
- Identifying unresolved uncertainties.

Use graduated assistance:

1. Question.
2. Hint.
3. Suggested technique.
4. Worked example.
5. Detailed explanation.

The user must remain free to request more direct assistance when necessary.

## 12.2 Engineering adviser

Provide contextual guidance on:

- Potential failure modes.
- Engineering trade-offs.
- Testing strategies.
- Architectural alternatives.
- Reliability considerations.

AI advice must be distinguishable from verified engineering conclusions.

## 12.3 Archivist

Support retrieval and synthesis of accumulated engineering experience.

Example questions:

- Why did I choose this architecture?
- What approaches failed before the final solution?
- What did I learn during this project?
- Which investigations demonstrate independent problem-solving?
- What evidence supports this technical decision?

Responses should reference original journal entries.

## 12.4 Technical tutor

Generate questions based on the user's actual engineering experience.

Support:

- Active recall.
- Technical interview practice.
- Explanation of previous projects.
- Identification of gaps in understanding.
- Presentation preparation.

## 12.5 Administrative assistance

Generate draft:

- Weekly summaries.
- Monthly reviews.
- Project timelines.
- Mentor preparation notes.
- Project retrospectives.

Require human review before incorporating generated content into professional records.

## 12.6 Interaction model

Prefer contextual assistance over a persistent general-purpose chatbot.

Potential actions:

- Challenge my reasoning.
- Suggest an engineering technique.
- Identify overlooked risks.
- Review my verification plan.
- Help me understand this concept.
- Retrieve related investigations.
- Test my understanding.
- Summarise this project's history.

## 12.7 AI safeguards

- Never silently modify original records.
- Never fabricate achievements or technical conclusions.
- Distinguish recorded facts from inference.
- Reference supporting records where applicable.
- Communicate uncertainty.
- Require explicit authorisation before transmitting content externally.
- Allow AI features to be disabled.
- Preserve complete non-AI functionality.

Do not introduce autonomous agents, vector databases or complex orchestration without a demonstrated requirement.

---

# 13. Visual and interaction design

## Design direction

Fieldnotes should feel like a well-crafted engineering instrument, archival notebook or technical publication.

Avoid conventional productivity-dashboard aesthetics.

## Visual characteristics

- Warm ivory backgrounds.
- Forest green and charcoal accents.
- Muted secondary colours.
- Editorial typography.
- Clear information hierarchy.
- Restrained borders.
- Generous writing space.
- Subtle grid structures.
- Minimal iconography.
- Minimal animation.

## Interaction characteristics

- Keyboard-friendly navigation.
- Fast, responsive interactions.
- Predictable control placement.
- Distraction-free writing environments.
- Clear save and error states.
- Accessible contrast and focus indicators.
- Responsive quick capture on mobile.
- Minimal navigation depth.

## Modes of interaction

**Capture:** fast recording with minimal interruption.

**Think:** sustained reasoning with structured scaffolding.

**Retrieve:** efficient recovery of previous knowledge and context.

**Reflect:** deliberate consolidation of experience.

Do not attempt to display all four modes simultaneously.

---

# 14. Conceptual data model

Prefer a small number of core entities.

## Project

Represents the broader engineering initiative.

## Investigation

Represents a particular problem, decision or technical exploration.

An investigation may belong to a project.

## JournalEntry

Represents a timestamped observation, thought, action or discovery.

An entry may belong to a project, investigation or both, with consistent associations.

## WeeklyReview

Represents weekly intentions and reflection.

## Technique

Represents an engineering reference document or reusable template.

## Reference

Represents an optional link to supporting material, a notebook page, approved documentation or another relevant record.

Calendar events remain externally managed and should not be unnecessarily duplicated.

Derive project histories, investigation timelines and review summaries from existing records.

Avoid maintaining multiple copies of the same information.

---

# 15. Technical architecture

The initial implementation should be a small, local-first modular monolith.

Suggested technologies:

- Python.
- FastAPI.
- SQLite.
- SQLAlchemy.
- Alembic.
- Jinja2.
- HTMX or minimal JavaScript.
- CSS.
- Pytest.
- Ruff.
- Git.

Separate:

- Presentation.
- Application logic.
- Persistence.
- External integrations.

These technology choices are provisional and may be revised if implementation constraints justify doing so.

Prioritise:

- Understandable code.
- Straightforward abstractions.
- Data integrity.
- Reproducible migrations.
- Testability.
- Error handling.
- Maintainability.
- Portability.
- Minimal operational overhead.

Do not introduce microservices, distributed infrastructure or a separate frontend framework without a clear requirement.

Use consistent timestamp storage and display dates in the Europe/London timezone.

---

# 16. Security and privacy

Fieldnotes is initially intended for personal, non-confidential professional development.

The application must not assume authorisation to store employer or client information on personal infrastructure.

Requirements:

- Local-only operation by default.
- No automatic ingestion of corporate systems.
- No unauthorised transmission to external AI services.
- No credentials committed to source control.
- Appropriate input validation.
- Protection against common web vulnerabilities.
- Minimal calendar permissions.
- Documented data handling.
- Backup and recovery procedures.
- Clear disclosure of security limitations.

Employer and client policies take precedence over application convenience.

Confidential project documentation must remain within approved corporate environments.

---

# 17. Implementation roadmap

## Phase 1 — Engineering foundation

Deliver a functional application containing:

- Persistent local storage.
- Quick capture.
- Chronological logbook.
- Projects.
- Investigations.
- Five fundamental engineering questions.
- Guided and independent reasoning modes.
- Weekly intentions and reflections.
- Basic search.
- Markdown and JSON export.
- Automated tests.

This phase must be independently useful.

## Phase 2 — Engineering toolkit

Introduce:

- Curated reference library.
- Reusable engineering templates.
- Contextual technique suggestions.
- Refined investigation timelines.
- Improved review capabilities.

Validate the usefulness of these features by capturing and revisiting independent learning questions.

## Phase 3 — Calendar integration

Introduce:

- Read-only calendar connectivity.
- Daily and weekly commitments.
- Optional calendar references.
- Graceful authentication and connectivity handling.

## Phase 4 — Selective AI assistance

Introduce only after identifying demonstrated limitations.

Start with one narrowly scoped capability, such as evidence-grounded weekly synthesis or contextual reasoning assistance.

Evaluate its usefulness before expanding.

---

# 18. MVP acceptance criteria

The minimum viable product is successful when the user can:

- Record an observation without mandatory categorisation.
- Retrieve previous observations through search.
- Associate records with projects and investigations.
- Approach an unfamiliar problem using the five fundamental questions.
- Choose the amount of guidance appropriate to the problem.
- Preserve initial hypotheses and subsequent discoveries.
- Record evidence supporting technical conclusions.
- Reconstruct the chronological history of an investigation.
- Set weekly intentions and complete a weekly reflection.
- Export their records in portable formats.
- Restart the application without losing saved information.
- Use the complete core workflow without AI or external connectivity.

Automated tests should cover core persistence, associations, search, date boundaries, input validation and exports.

---

# 19. Product evaluation

Evaluate the application through observed use rather than feature count.

## Usability

Initial design targets:

- Capture a brief observation within 10 seconds.
- Resume an investigation within 30 seconds.
- Retrieve a previous technical decision within 30 seconds.
- Complete an ordinary daily log within five minutes.

These are provisional usability targets, not personal performance requirements.

## Educational effectiveness

Investigate whether the user increasingly:

- Understands problems before implementing solutions.
- Forms independent hypotheses.
- Recognises relevant engineering techniques.
- Considers alternatives and trade-offs.
- Anticipates failures.
- Verifies conclusions with evidence.
- Explains previous technical work clearly.
- Approaches unfamiliar problems with greater independence.

Evaluate these by revisiting a personal investigation, explaining the result from the evidence and applying the lesson under a changed assumption.

## Administrative cost

Assess whether:

- Features are naturally used.
- Documentation interrupts engineering work.
- Information is duplicated.
- Guidance becomes unnecessarily repetitive.
- AI assistance saves meaningful effort.
- The system introduces additional stress.

Remove or simplify features that do not justify their cost.

---

# 20. Explicit non-goals

Fieldnotes is not intended to become:

- A project management platform.
- An IDE.
- A replacement calendar.
- A corporate documentation platform.
- A timesheet system.
- An automated code-generation agent.
- A comprehensive engineering encyclopaedia.
- A productivity measurement system.
- A gamified learning platform.
- A substitute for professional mentoring.
- A rigid engineering methodology.
- An assessment of the user's professional worth.

It must not encourage perfectionism, excessive documentation or dependence on its own guidance.

---

# 21. Product development principles

Apply the same engineering principles to developing Fieldnotes itself.

Before introducing a feature, establish:

1. What problem is happening, and why?
2. How could it be solved?
3. What could go wrong?
4. How will the improvement be verified?
5. What can be learnt from its use?

Build incrementally.

Observe actual behaviour.

Challenge assumptions.

Prefer simplicity.

Document significant decisions.

Verify functionality.

Remove unnecessary complexity.

The application should embody the engineering craftsmanship it seeks to cultivate.

---

# 22. Definition of success

Fieldnotes succeeds when the engineer becomes increasingly capable of:

- Approaching unfamiliar problems systematically.
- Thinking independently.
- Making evidence-based decisions.
- Understanding complex systems.
- Producing reliable and maintainable work.
- Communicating technical reasoning.
- Preserving and retrieving professional experience.
- Learning from mistakes without unnecessary self-criticism.
- Working purposefully without excessive administrative burden.

The ultimate objective is not increased application usage.

It is increased engineering competence, confidence, independence and judgement.

**Fieldnotes: an instrument for thinking, working, learning and remembering.**

## **Product hierarchy**

## **Recommended repository documentation**

Give Codex this specification as `docs/PRODUCT.md` and maintain supporting documents separately.

```
fieldnotes/
├── AGENTS.md
├── README.md
├── docs/
│   ├── PRODUCT.md
│   ├── UX_HCI.md
│   ├── ARCHITECTURE.md
│   ├── DECISIONS.md
│   └── ROADMAP.md
├── app/
├── tests/
└── migrations/
```

The specification describes the intended product, not a commitment to implement every feature immediately. The architecture, usability targets and guidance modes are proposed decisions that still require validation through practical use.

I would particularly emphasise the **Engineering Workbench** during development. A journal records experience, but the Workbench is what makes Fieldnotes distinctive: it provides the scaffolding through which you develop your professional engineering judgement.
