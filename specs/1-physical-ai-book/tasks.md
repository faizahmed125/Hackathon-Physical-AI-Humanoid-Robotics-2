# Tasks: Physical AI & Humanoid Robotics — A Spec-Driven Book

**Input**: Design documents from `/specs/1-physical-ai-book/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The feature specification does not explicitly request tests. However, the nature of the project (code examples) implicitly requires validation. I will include validation tasks.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story?] Description with file path`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create Docusaurus project structure in book-site/ subdirectory
- [X] T002 Configure basic Docusaurus settings in book-site/docusaurus.config.ts
- [ ] T003 [P] Set up Git for version control and initial commit
- [ ] T004 Install Docusaurus dependencies via npm install
- [ ] T005 Create empty book-site/sidebars.ts file for navigation
- [ ] T006 Create initial book-site/docs directory and book-site/docs/index.md for landing page
- [ ] T007 Create initial /examples directory for code samples
- [ ] T008 [P] Configure initial GitHub Pages deployment in book-site/package.json

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T009 Design and implement Docusaurus sidebar navigation in book-site/sidebars.ts based on book structure
- [ ] T010 Implement default styling and theming for Docusaurus site in book-site/src/css/custom.css
- [ ] T011 Create template for chapter Markdown files (including placeholders for diagrams, code, exercises)
- [ ] T012 Establish consistent folder naming convention for book-site/docs and /examples directories
- [ ] T013 Create an initial build and deploy to GitHub Pages to verify setup

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Student Learning Journey (Priority: P1) 🎯 MVP

**Goal**: Provide a clear, progressive learning path from foundational concepts to a complete capstone project.

**Independent Test**: A student can start from Chapter 1 and sequentially follow the tutorials, successfully running the code and understanding the concepts in each module, culminating in a working capstone project.

### Implementation for User Story 1

- [ ] T014 [US1] Draft "Introduction to Physical AI" chapter in book-site/docs/intro/index.md
- [ ] T015 [US1] Draft "Module 1: ROS 2 Nervous System" chapters in book-site/docs/ros2/
- [ ] T016 [P] [US1] Create basic ROS 2 code examples for Module 1 in examples/ros2/
- [ ] T017 [US1] Draft "Module 2: The Digital Twin (Simulation)" chapters in book-site/docs/digital-twin/
- [ ] T018 [P] [US1] Create basic simulation examples for Module 2 in examples/digital-twin/
- [ ] T019 [US1] Draft "Module 3: AI Robot Brain (Perception + Navigation)" chapters (initial overview) in book-site/docs/ai-robot-brain/
- [ ] T020 [US1] Outline "Module 4: Vision-Language-Action (VLA)" chapters in book-site/docs/vla/
- [ ] T021 [US1] Outline "Capstone: Autonomous Humanoid Pipeline" chapter in book-site/docs/capstone/
- [ ] T022 [US1] Draft "Appendices" content in book-site/docs/appendices/

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Developer Skill Bridge (Priority: P2)

**Goal**: Provide practical, hands-on examples for ROS 2, Gazebo, and NVIDIA Isaac to bridge AI knowledge to physical robotics.

**Independent Test**: A developer can pick any module (e.g., "NVIDIA Isaac"), follow the setup, and successfully run the code examples for that specific technology without needing to complete all previous modules.

### Implementation for User Story 2

- [ ] T023 [US2] Enhance "Module 3: AI Robot Brain" chapters with detailed NVIDIA Isaac Sim & Isaac ROS tutorials in book-site/docs/ai-robot-brain/
- [ ] T024 [P] [US2] Create detailed NVIDIA Isaac Sim examples in examples/isaac-sim/
- [ ] T025 [US2] Enhance "Module 4: Vision-Language-Action (VLA)" chapters with detailed Whisper + LLM + ROS 2 Planning tutorials in book-site/docs/vla/
- [ ] T026 [P] [US2] Create VLA integration code examples in examples/vla/
- [ ] T027 [US2] Develop the step-by-step Capstone Project walkthrough in book-site/docs/capstone/
- [ ] T028 [P] [US2] Create all capstone project code examples in examples/capstone/

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Educator Course Material (Priority: P3)

**Goal**: Provide modular, well-documented course material with clear learning objectives and exercises.

**Independent Test**: An educator can create a syllabus for a semester-long course by assigning chapters as weekly readings and exercises.

### Implementation for User Story 3

- [ ] T029 [US3] Review all chapters for clarity, consistency, and accuracy based on educator perspective
- [ ] T030 [US3] Add learning objectives to each chapter
- [ ] T031 [US3] Add exercises and challenge problems to each chapter
- [ ] T032 [US3] Ensure alignment with hackathon curriculum (if applicable, in notes)

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T033 Proofread and edit all book content for grammar, spelling, and readability
- [ ] T034 Verify all internal and external links are functional
- [ ] T035 Review all code examples for consistency and best practices
- [ ] T036 Final Docusaurus build and deploy to GitHub Pages
- [ ] T037 Ensure all images have alt-text and diagrams are clear (book-site/docs/img/)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (if tests requested):
# Not applicable as tests are not explicitly requested, but code examples need validation.
# For example:
Task: "Validate ROS 2 code examples in examples/ros2/"

# Launch all content creation for User Story 1 together:
Task: "Draft 'Introduction to Physical AI' chapter in book-site/docs/intro/index.md"
Task: "Draft 'Module 1: ROS 2 Nervous System' chapters in book-site/docs/ros2/"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
