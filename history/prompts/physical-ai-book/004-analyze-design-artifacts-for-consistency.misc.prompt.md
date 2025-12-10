---
id: 004
title: Analyze Design Artifacts for Consistency
stage: misc
date: 2025-12-10
surface: agent
model: gemini
feature: physical-ai-book
branch: 1-physical-ai-book
user: "USER"
command: /sp.analyze
labels: [analysis, consistency]
links:
  spec: ../../specs/1-physical-ai-book/spec.md
  plan: ../../specs/1-physical-ai-book/plan.md
  tasks: ../../specs/1-physical-ai-book/tasks.md
  constitution: ../../../.specify/memory/constitution.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/1-physical-ai-book/plan.md
tests:
 - none
---

## Prompt

---
description: Perform a non-destructive cross-artifact consistency and quality analysis across spec.md, plan.md, and tasks.md after task generation.
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).
...

## Response snapshot

The analysis of design artifacts for consistency and quality has been completed. One MEDIUM severity issue regarding the ROS 2 distribution was identified and has been remediated by updating `plan.md`.

## Outcome

- ✅ Impact: High - Ensures consistency across design artifacts and remediates a medium-severity issue.
- 🧪 Tests: N/A
- 📁 Files: 1 modified (`specs/1-physical-ai-book/plan.md`)
- 🔁 Next prompts: The user can now resume the implementation phase (`/sp.implement`) or choose to address the LOW severity issues.
- 🧠 Reflection: The analysis workflow successfully identified and allowed for remediation of an important consistency issue.

## Evaluation notes (flywheel)

- Failure modes observed: None.
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment: N/A
