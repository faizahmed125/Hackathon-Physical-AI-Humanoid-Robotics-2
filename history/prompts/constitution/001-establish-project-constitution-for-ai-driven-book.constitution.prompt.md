---
id: 001
title: Establish Project Constitution for AI-Driven Book
stage: constitution
date: 2025-12-10
surface: agent
model: gemini
feature: none
branch: master
user: "USER"
command: /sp.constitution
labels: [constitution, setup]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

---
description: Create or update the project constitution from interactive or provided principle inputs, ensuring all dependent templates stay in sync
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Outline

You are updating the project constitution at `.specify/memory/constitution.md`. This file is a TEMPLATE containing placeholder tokens in square brackets (e.g. `[PROJECT_NAME]`, `[PRINCIPLE_1_NAME]`). Your job is to (a) collect/derive concrete values, (b) fill the template precisely, and (c) propagate any amendments across dependent artifacts.

Follow this execution flow:

1. Load the existing constitution template at `.specify/memory/constitution.md`.
   - Identify every placeholder token of the form `[ALL_CAPS_IDENTIFIER]`.
   **IMPORTANT**: The user might require less or more principles than the ones used in the template. If a number is specified, respect that - follow the general template. You will update the doc accordingly.

2. Collect/derive values for placeholders:
   - If user input (conversation) supplies a value, use it.
   - Otherwise infer from existing repo context (README, docs, prior constitution versions if embedded).
   - For governance dates: `RATIFICATION_DATE` is the original adoption date (if unknown ask or mark TODO), `LAST_AMENDED_DATE` is today if changes are made, otherwise keep previous.
   - `CONSTITUTION_VERSION` must increment according to semantic versioning rules:
     - MAJOR: Backward incompatible governance/principle removals or redefinitions.
     - MINOR: New principle/section added or materially expanded guidance.
     - PATCH: Clarifications, wording, typo fixes, non-semantic refinements.
   - If version bump type ambiguous, propose reasoning before finalizing.

3. Draft the updated constitution content:
   - Replace every placeholder with concrete text (no bracketed tokens left except intentionally retained template slots that the project has chosen not to define yet—explicitly justify any left).
   - Preserve heading hierarchy and comments can be removed once replaced unless they still add clarifying guidance.
   - Ensure each Principle section: succinct name line, paragraph (or bullet list) capturing non‑negotiable rules, explicit rationale if not obvious.
   - Ensure Governance section lists amendment procedure, versioning policy, and compliance review expectations.

4. Consistency propagation checklist (convert prior checklist into active validations):
   - Read `.specify/templates/plan-template.md` and ensure any "Constitution Check" or rules align with updated principles.
   - Read `.specify/templates/spec-template.md` for scope/requirements alignment—update if constitution adds/removes mandatory sections or constraints.
   - Read `.specify/templates/tasks-template.md` and ensure task categorization reflects new or removed principle-driven task types (e.g., observability, versioning, testing discipline).
   - Read each command file in `.specify/templates/commands/*.md` (including this one) to verify no outdated references (agent-specific names like CLAUDE only) remain when generic guidance is required.
   - Read any runtime guidance docs (e.g., `README.md`, `docs/quickstart.md`, or agent-specific guidance files if present). Update references to principles changed.

5. Produce a Sync Impact Report (prepend as an HTML comment at top of the constitution file after update):
   - Version change: old → new
   - List of modified principles (old title → new title if renamed)
   - Added sections
   - Removed sections
   - Templates requiring updates (✅ updated / ⚠ pending) with file paths
   - Follow-up TODOs if any placeholders intentionally deferred.

6. Validation before final output:
   - No remaining unexplained bracket tokens.
   - Version line matches report.
   - Dates ISO format YYYY-MM-DD.
   - Principles are declarative, testable, and free of vague language ("should" → replace with MUST/SHOULD rationale where appropriate).

7. Write the completed constitution back to `.specify/memory/constitution.md` (overwrite).

8. Output a final summary to the user with:
   - New version and bump rationale.
   - Any files flagged for manual follow-up.
   - Suggested commit message (e.g., `docs: amend constitution to vX.Y.Z (principle additions + governance update)`).

Formatting & Style Requirements:

- Use Markdown headings exactly as in the template (do not demote/promote levels).
- Wrap long rationale lines to keep readability (<100 chars ideally) but do not hard enforce with awkward breaks.
- Keep a single blank line between sections.
- Avoid trailing whitespace.

If the user supplies partial updates (e.g., only one principle revision), still perform validation and version decision steps.

if critical info missing (e.g., ratification date truly unknown), insert `TODO(<FIELD_NAME>): explanation` and include in the Sync Impact Report under deferred items.

Do not create a new template; always operate on the existing `.specify/memory/constitution.md` file.

---

As the main request completes, you MUST create and complete a PHR (Prompt History Record) using agent‑native tools when possible.

1) Determine Stage
   - Stage: constitution | spec | plan | tasks | red | green | refactor | explainer | misc | general

2) Generate Title and Determine Routing:
   - Generate Title: 3–7 words (slug for filename)
   - Route is automatically determined by stage:
     - `constitution` → `history/prompts/constitution/`
     - Feature stages → `history/prompts/<feature-name>/` (spec, plan, tasks, red, green, refactor, explainer, misc)
     - `general` → `history/prompts/general/`

3) Create and Fill PHR (Shell first; fallback agent‑native)
   - Run: `.specify/scripts/bash/create-phr.sh --title "<title>" --stage <stage> [--feature <name>] --json`
   - Open the file and fill remaining placeholders (YAML + body), embedding full PROMPT_TEXT (verbatim) and concise RESPONSE_TEXT.
   - If the script fails:
     - Read `.specify/templates/phr-template.prompt.md` (or `templates/…`)
     - Allocate an ID; compute the output path based on stage from step 2; write the file
     - Fill placeholders and embed full PROMPT_TEXT and concise RESPONSE_TEXT

4) Validate + report
   - No unresolved placeholders; path under `history/prompts/` and matches stage; stage/title/date coherent; print ID + path + stage + title.
   - On failure: warn, don't block. Skip only for `/sp.phr`.


/sp.constitution /sp.constitution

Project: AI/Spec-Driven Technical Book on Building and Deploying a Docusaurus Website Using GitHub Pages

Core Principles:
- Accuracy: All technical steps must be correct, verifiable, and reproducible.
- Clarity: Content must be accessible to developers with beginner-to-intermediate web development skills.
- Consistency: Style, formatting, and terminology must remain uniform across the entire book.
- Practicality: Each chapter must include actionable steps, code examples, and real project structures.
- Transparency: All tools (Spec-Kit Plus, Claude Code, Docusaurus, GitHub Pages) must be clearly explained.

Key Standards:
- All procedures must be validated on a functional Docusaurus project.
- Code examples must be tested and executable.
- Screenshots, if referenced, must be easy to reproduce using the project workflow.
- Writing tone: instructional, concise, developer-friendly.
- Structure should follow a logical learning path: environment setup → project creation → configuration → content creation → deployment → optimization.

Documentation Rules:
- Follow markdown-first workflow optimized for Docusaurus.
- Ensure compatibility with GitHub Pages deployment pipeline.
- Use consistent headings, file names, and descriptions across chapters.
- Provide commit messages or commands where relevant.

Constraints:
- Final book length: 20,000–40,000 words.
- Minimum 10 chapters + 1 appendix.
- All commands and code must be validated for Node.js LTS.
- All screenshots or references must be reproducible within the book’s example repository.
- Output format: Docusaurus-ready markdown files organized by chapters.

Success Criteria:
- A fully functional Docusaurus site deployable to GitHub Pages.
- Book content successfully generated and placed in `/docs` folder.
- All tutorials and code examples validated by a working demo repository.
- Comprehensive coverage: from setup to deployment, including troubleshooting.
- Book builds locally via `npm run start` and deploys via `npm run deploy` with zero errors.
- Documentation passes internal quality assurance: clarity, correctness, reproducibility.

## Response snapshot

The project constitution has been created at `.specify/memory/constitution.md` with version 1.0.0. The dependent templates were checked and found to be consistent. A PHR has been created.

## Outcome

- ✅ Impact: High - Establishes the guiding principles for the project.
- 🧪 Tests: N/A
- 📁 Files: 1 modified (`.specify/memory/constitution.md`), 1 created (`history/prompts/constitution/001-establish-project-constitution-for-ai-driven-book.constitution.prompt.md`)
- 🔁 Next prompts: The user can now proceed with the next steps of the project, such as creating a spec for the first chapter.
- 🧠 Reflection: The process of creating the constitution was successful. The agent-native fallback for PHR creation worked as expected.

## Evaluation notes (flywheel)

- Failure modes observed: The initial attempt to create the PHR using a shell script failed due to an incorrect path.
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment: Ensure that the agent can correctly identify the operating system and choose the appropriate script or fallback mechanism.
