---
id: 003
title: Generate Tasks for Physical AI Book Content
stage: tasks
date: 2025-12-10
surface: agent
model: gemini
feature: physical-ai-book
branch: 1-physical-ai-book
user: "USER"
command: /sp.tasks
labels: [tasks, planning]
links:
  spec: ../../specs/1-physical-ai-book/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/1-physical-ai-book/tasks.md
tests:
 - none
---

## Prompt

---
description: Generate an actionable, dependency-ordered tasks.md for the feature based on available design artifacts.
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Outline

1. **Setup**: Run `.specify/scripts/powershell/check-prerequisites.ps1 -Json` from repo root and parse FEATURE_DIR and AVAILABLE_DOCS list. All paths must be absolute. For single quotes in args like "I'm Groot", use escape syntax: e.g 'I'\''m Groot' (or double-quote if possible: "I'm Groot").
...

## Response snapshot

The `tasks.md` file has been generated for the "Physical AI & Humanoid Robotics" book. It includes a detailed list of tasks organized by user story, along with phase dependencies and parallel execution opportunities. The file is located at `specs/1-physical-ai-book/tasks.md`.

## Outcome

- ✅ Impact: High - Provides a detailed, actionable plan for implementing the book content.
- 🧪 Tests: N/A
- 📁 Files: 1 created (`specs/1-physical-ai-book/tasks.md`)
- 🔁 Next prompts: The user can now proceed with implementing the tasks, typically by using `/sp.implement`.
- 🧠 Reflection: The task generation process was successful, producing a comprehensive and well-structured task list from the design artifacts.

## Evaluation notes (flywheel)

- Failure modes observed: None.
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment: N/A
