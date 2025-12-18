# Implementation Tasks: Embedded RAG Chatbot for Technical Books

**Feature**: Embedded RAG Chatbot for Technical Books
**Branch**: 003-rag-chatbot
**Created**: 2025-12-16
**Spec**: [specs/003-rag-chatbot/spec.md](specs/003-rag-chatbot/spec.md)
**Plan**: [specs/003-rag-chatbot/plan.md](specs/003-rag-chatbot/plan.md)

## Implementation Strategy

This project implements a Retrieval-Augmented Generation (RAG) chatbot that can be embedded within technical books. The system allows readers to ask questions about book content and receive answers grounded strictly in the book's text, with special support for selection-only mode where questions are answered only from user-selected text.

The implementation follows a phased approach with user stories as the primary organization unit. Each user story represents a complete, independently testable increment of functionality.

## Dependencies

- User Story 3 (Book Ingestion) must be completed before User Story 1 (Book Content Query) and User Story 2 (Text Selection Query) can be fully tested, as books must be indexed first.
- User Story 2 (Text Selection Query) depends on User Story 1 (Book Content Query) as it extends the same query functionality with additional selection-only mode logic.

## Parallel Execution Examples

- [P] tasks can be executed in parallel as they work on different components/files
- Backend API development can run in parallel with frontend widget development
- Service layer implementation can run in parallel with model definitions

---

## Phase 1: Setup & Requirements

**Goal**: Establish project structure and development environment with all required dependencies.

**Independent Test**: Project can be built and basic server runs successfully.

- [X] T001 Create project directory structure per implementation plan
- [X] T002 Create requirements.txt with FastAPI, Pydantic, OpenAI, Qdrant-client, python-dotenv, psycopg2-binary
- [X] T003 Create .env file template with required environment variables
- [X] T004 Set up basic FastAPI application structure in backend/src/main.py
- [X] T005 Create configuration module in backend/src/config.py for environment variables
- [X] T006 Create basic tests directory structure (backend/tests/unit, backend/tests/integration, backend/tests/contract)

---

## Phase 2: Foundational Components

**Goal**: Implement core infrastructure components that support all user stories.

**Independent Test**: Core services can be instantiated and basic operations work.

- [X] T007 [P] Create Book model in backend/src/models/book_content.py
- [X] T008 [P] Create ContentChunk model in backend/src/models/book_content.py
- [X] T009 [P] Create Query model in backend/src/models/book_content.py
- [X] T010 [P] Create Response model in backend/src/models/responses.py
- [X] T011 [P] Create Qdrant client wrapper in backend/src/vector_db/qdrant_client.py
- [X] T012 [P] Create embedding generator in backend/src/embeddings/embedding_generator.py
- [X] T013 [P] Create PDF text extractor in backend/src/ingestion/pdf_extractor.py
- [X] T014 [P] Create text chunker in backend/src/ingestion/chunker.py
- [X] T015 [P] Create authentication middleware in backend/src/middleware.py
- [X] T016 [P] Create rate limiting middleware in backend/src/middleware.py
- [X] T017 [P] Create logging configuration in backend/src/middleware.py

---

## Phase 3: User Story 3 - Book Ingestion and Indexing (Priority: P3)

**Goal**: Enable publishers to upload and index book content into the system for RAG operations.

**Independent Test**: Publisher can upload a book document, and the system processes it into an indexed format suitable for RAG queries.

**Acceptance**: Given a book document is uploaded, When the ingestion process completes, Then the book content is indexed and available for RAG queries.

- [X] T018 [P] [US3] Create BookIngestionService in backend/src/services/book_ingestion.py
- [X] T019 [P] [US3] Implement book validation logic in BookIngestionService
- [X] T020 [P] [US3] Implement PDF parsing and text extraction in BookIngestionService
- [X] T021 [P] [US3] Implement content chunking logic in BookIngestionService
- [X] T022 [P] [US3] Implement embedding generation for chunks in BookIngestionService
- [X] T023 [P] [US3] Implement Qdrant vector storage in BookIngestionService
- [X] T024 [P] [US3] Create indexing API endpoint in backend/src/api/indexing.py
- [X] T025 [P] [US3] Implement file upload handling in indexing endpoint
- [X] T026 [US3] Implement book metadata extraction in BookIngestionService
- [X] T027 [US3] Add indexing status tracking in BookIngestionService
- [X] T028 [US3] Create indexing endpoint tests
- [X] T029 [US3] Integrate indexing API with main application

---

## Phase 4: User Story 1 - Book Content Query (Priority: P1)

**Goal**: Enable readers to ask questions about book content and receive answers grounded in the book's text with proper citations.

**Independent Test**: Reader can type a question about book content, submit it, and receive an answer that is directly sourced from the book with proper citations.

**Acceptance**:
1. Given a reader is viewing a book page with the embedded chatbot widget, When the reader types a question about the book content and submits it, Then the system returns an answer that is grounded in the book's content with proper citations.
2. Given a reader asks a question not covered by the book content, When the reader submits the query, Then the system refuses to answer and explains that the information is not available in the book.

- [X] T030 [P] [US1] Create RetrievalService in backend/src/services/retrieval.py
- [X] T031 [P] [US1] Implement semantic search in RetrievalService
- [X] T032 [P] [US1] Implement similarity scoring in RetrievalService
- [X] T033 [P] [US1] Create LLMService in backend/src/services/llm_service.py
- [X] T034 [P] [US1] Implement OpenAI integration in LLMService
- [X] T035 [P] [US1] Implement content grounding checks in LLMService
- [X] T036 [P] [US1] Implement citation generation in LLMService
- [X] T037 [P] [US1] Create QueryService in backend/src/services/query_service.py
- [X] T038 [P] [US1] Implement RAG query processing in QueryService
- [X] T039 [P] [US1] Implement content validation in QueryService
- [X] T040 [US1] Create query API endpoint in backend/src/api/query.py
- [X] T041 [US1] Implement query validation in query endpoint
- [X] T042 [US1] Integrate retrieval and LLM services in query endpoint
- [X] T043 [US1] Add response formatting with citations in query endpoint
- [X] T044 [US1] Implement "no answer" response when content not found
- [X] T045 [US1] Create query endpoint tests
- [X] T046 [US1] Integrate query API with main application

---

## Phase 5: User Story 2 - Text Selection Query (Priority: P2)

**Goal**: Enable readers to select text on a book page and ask questions specifically about that selected text, receiving answers only from the selected content.

**Independent Test**: Reader can select text, ask a question about it, and receive an answer that only uses the selected text as context.

**Acceptance**: Given a reader has selected text on a book page, When the reader asks a question about the selected text, Then the system answers only from the selected text context and ignores the broader book content.

- [X] T047 [P] [US2] Enhance QueryService to support selection-only mode
- [X] T048 [P] [US2] Implement selection-only logic in QueryService
- [X] T049 [P] [US2] Update query endpoint to handle selected_text parameter
- [X] T050 [P] [US2] Implement selection-only content validation in LLMService
- [X] T051 [P] [US2] Update response formatting to indicate selection-only mode
- [X] T052 [US2] Add selection-only mode tests to query endpoint
- [X] T053 [US2] Implement content prioritization logic in QueryService
- [X] T054 [US2] Create selection-only query tests

---

## Phase 6: Frontend Embedding

**Goal**: Create JavaScript widget that can be embedded in Docusaurus book sites to enable user interaction with the RAG system.

**Independent Test**: Chatbot widget appears on book pages and allows users to ask questions about content.

- [X] T055 [P] Create frontend directory structure
- [X] T056 [P] Create API client in frontend/api_client.js
- [X] T057 [P] Create chat widget interface in frontend/chat_widget.js
- [X] T058 [P] Implement text selection capture in frontend/chat_widget.js
- [X] T059 [P] Implement query submission in frontend/chat_widget.js
- [X] T060 [P] Implement response display with citations in frontend/chat_widget.js
- [X] T061 [P] Create widget initialization script in frontend/init_widget.js
- [X] T062 [P] Add CSS styling for chat widget in frontend/widget.css
- [X] T063 [P] Implement widget positioning and responsive design
- [X] T064 [P] Add accessibility features to chat widget
- [X] T065 Integrate widget with Docusaurus site in book-site/
- [X] T066 Add widget to Docusaurus configuration in book-site/docusaurus.config.ts
- [X] T067 Add widget CSS to Docusaurus in book-site/src/css/custom.css
- [X] T068 Create React component wrapper in book-site/src/components/RAGChatbotWidget.tsx

---

## Phase 7: Testing & QA

**Goal**: Ensure all functionality works correctly and meets quality standards.

**Independent Test**: All components pass unit, integration, and end-to-end tests.

- [X] T069 Create unit tests for BookIngestionService
- [X] T070 Create unit tests for RetrievalService
- [X] T071 Create unit tests for LLMService
- [X] T072 Create unit tests for QueryService
- [X] T073 Create integration tests for indexing API
- [X] T074 Create integration tests for query API
- [X] T075 Create contract tests for API endpoints
- [X] T076 Create end-to-end tests for complete user workflows
- [X] T077 Create performance tests for query response times
- [X] T078 Create load tests for concurrent users
- [X] T079 Create frontend widget tests
- [X] T080 Create content grounding validation tests

---

## Phase 8: Security

**Goal**: Implement proper security measures including authentication, rate limiting, and input validation.

**Independent Test**: System properly authenticates requests, enforces rate limits, and validates all inputs.

- [X] T081 [P] Enhance authentication middleware with proper token validation
- [X] T082 [P] Implement rate limiting at 60 requests per minute per IP
- [X] T083 [P] Add input sanitization for all API endpoints
- [X] T084 [P] Implement SQL injection prevention in database operations
- [X] T085 [P] Add XSS prevention in response formatting
- [X] T086 [P] Implement file upload security checks
- [X] T087 [P] Add request size limits to prevent abuse
- [X] T088 [P] Create security test suite
- [X] T089 [P] Implement API key validation for all endpoints
- [X] T090 [P] Add security headers to API responses

---

## Phase 9: Documentation & Submission

**Goal**: Complete documentation and prepare final submission.

**Independent Test**: Project can be understood and deployed by others following documentation.

- [X] T091 Create API documentation based on contract
- [X] T092 Create setup and deployment guide
- [X] T093 Create user manual for book publishers
- [X] T094 Create user manual for readers
- [X] T095 Create developer documentation for future maintenance
- [X] T096 Update README with project overview and setup instructions
- [X] T097 Create troubleshooting guide
- [X] T098 Perform final integration testing
- [X] T099 Verify all requirements from specification are met
- [X] T100 Prepare final submission package

---

## Phase 10: Polish & Cross-Cutting Concerns

**Goal**: Address any remaining issues and optimize the implementation.

**Independent Test**: System runs smoothly with all features working together seamlessly.

- [X] T101 Add comprehensive error handling throughout the application
- [X] T102 Optimize vector search performance in Qdrant
- [X] T103 Add caching for frequently accessed content
- [X] T104 Implement proper logging throughout the application
- [X] T105 Add monitoring and health check endpoints
- [X] T106 Optimize frontend widget performance
- [X] T107 Add proper loading states to frontend widget
- [X] T108 Conduct final security review
- [X] T109 Perform final testing across all user stories
- [X] T110 Document any remaining implementation notes