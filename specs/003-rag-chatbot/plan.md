# Implementation Plan: Embedded RAG Chatbot for Technical Books

**Branch**: `003-rag-chatbot` | **Date**: 2025-12-16 | **Spec**: [specs/003-rag-chatbot/spec.md]
**Input**: Feature specification from `/specs/003-rag-chatbot/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of a Retrieval-Augmented Generation (RAG) chatbot that can be embedded within technical books. The system allows readers to ask questions about book content and receive answers grounded strictly in the book's text, with special support for selection-only mode where questions are answered only from user-selected text. The backend uses FastAPI with Qdrant Cloud for vector storage and OpenAI for embeddings and responses, while the frontend provides a JavaScript widget for Docusaurus integration.

## Technical Context

**Language/Version**: Python 3.11, JavaScript (ES2020)
**Primary Dependencies**: FastAPI, Pydantic, OpenAI SDK, Qdrant client, Neon Postgres connector
**Storage**: Qdrant Cloud (vector database), Neon Serverless Postgres (metadata)
**Testing**: pytest for backend, Jest for frontend (if needed), integration tests for API
**Target Platform**: Linux/Mac/Windows server (backend), Web browsers (frontend)
**Project Type**: Web application (backend API + frontend widget)
**Performance Goals**: <5 second response time for 90% of queries, handle 10 concurrent users
**Constraints**: Qdrant Cloud Free Tier limits (100K vectors, 5GB storage), Neon free tier limits, no external knowledge usage
**Scale/Scope**: Single book instance with up to 100K content chunks, supporting multiple concurrent readers

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Content Grounding**: System MUST answer ONLY from provided book context or selected text - PASSED
- **External Knowledge Prohibition**: System MUST never use external knowledge or hallucinate - PASSED
- **Citation Requirement**: Every response MUST include proper citations - PASSED
- **Selection-Only Mode**: System MUST support answering strictly from user-selected text - PASSED
- **Free Tier Compliance**: Implementation must work within Qdrant Cloud and Neon free tier limits - PASSED
- **Security**: Rate limiting and input sanitization required - PASSED

## Project Structure

### Documentation (this feature)

```text
specs/003-rag-chatbot/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── main.py
│   ├── config.py
│   ├── models/
│   │   ├── book_content.py
│   │   └── responses.py
│   ├── services/
│   │   ├── book_ingestion.py
│   │   ├── retrieval.py
│   │   ├── llm_service.py
│   │   └── query_service.py
│   ├── api/
│   │   ├── indexing.py
│   │   └── query.py
│   ├── ingestion/
│   │   ├── pdf_extractor.py
│   │   └── chunker.py
│   ├── embeddings/
│   │   └── embedding_generator.py
│   ├── vector_db/
│   │   └── qdrant_client.py
│   └── middleware.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── contract/
└── requirements.txt

frontend/
├── chat_widget.js
├── api_client.js
└── init_widget.js

book-site/
├── static/
│   └── rag-chatbot/
│       ├── chat_widget.js
│       ├── api_client.js
│       └── init_widget.js
├── src/
│   └── components/
│       └── RAGChatbotWidget.tsx
├── docusaurus.config.ts
└── src/
    └── css/
        └── custom.css
```

**Structure Decision**: Web application with separate backend API service and frontend widget for Docusaurus integration. The backend handles all RAG processing and API endpoints, while the frontend provides the embeddable chat widget. The book-site contains the Docusaurus integration with the widget assets.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Multiple external dependencies | RAG functionality requires vector DB, LLM, and storage | Would need to build from scratch which is infeasible for hackathon |
| Complex architecture | Required for proper separation of concerns and scalability | Simple monolithic approach wouldn't support proper RAG workflow |