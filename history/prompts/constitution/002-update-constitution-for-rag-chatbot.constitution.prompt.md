---
id: 002
title: Update Constitution for RAG Chatbot
stage: constitution
date: 2025-12-15
surface: agent
model: gemini-pro
feature: physical-ai-book
branch: 1-physical-ai-book
user: faizahmed125
command: /sp.constitution
labels: [constitution, rag, chatbot]
links:
  spec: specs/1-physical-ai-book/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

/sp.constitution # Project Constitution

## Project Title

**Integrated Retrieval-Augmented Generation (RAG) Chatbot for a Published Book**

## Project Vision

To build an intelligent, reliable, and user-friendly RAG chatbot embedded within a published book that enables readers to ask questions and receive accurate, context-aware answers strictly derived from the book’s content or from user-selected text.

## Problem Statement

Readers often struggle to quickly understand, recall, or contextualize information within long-form books. Traditional search lacks semantic understanding and does not adapt to reader intent or selected passages. There is a need for an embedded AI assistant that can answer questions directly from the book while maintaining accuracy, transparency, and content boundaries.

## Objectives

1. Develop a Retrieval-Augmented Generation (RAG) chatbot integrated into a published book.
2. Ensure the chatbot answers questions using only indexed book content.
3. Implement a strict **selection-only mode** where answers are generated exclusively from user-selected text.
4. Provide transparent citations (page, chapter, paragraph, or selected text).
5. Deliver a scalable, secure, and low-latency system suitable for real-world use.

## Scope

### In Scope

* Indexing book content (PDF / ePub / HTML / text)
* Semantic retrieval using vector embeddings
* Question answering using OpenAI Agents/ChatKit
* FastAPI backend services
* Qdrant Cloud Free Tier vector database
* Embedded frontend chatbot widget
* Source citations with every response

### Out of Scope

* Answering questions using external or general knowledge
* Content generation beyond the provided book text
* Multi-book comparison (unless explicitly extended later)

## Key Features

* **Context-Aware Q&A:** Answers based on retrieved book sections
* **Selection-Only Mode:** Answers restricted to highlighted text
* **Citation Support:** Page/chapter/paragraph references
* **Streaming Responses:** Real-time answer generation
* **Embeddable Widget:** Easy integration into book viewers
* **Fallback Handling:** Graceful refusal when information is unavailable

## Technology Stack

* **Backend:** FastAPI (Python)
* **LLM Orchestration:** OpenAI Agents / ChatKit SDKs
* **Vector Database:** Qdrant Cloud (Free Tier)
* **Embeddings:** OpenAI Embedding Models
* **Frontend:** JavaScript embeddable widget
* **Protocols:** REST APIs, WebSockets or Server-Sent Events (SSE)

## System Prompt (Core AI Instruction)

```
You are an AI-powered RAG chatbot for a book.
Answer questions using ONLY the provided CONTEXT.
If SELECTED_TEXT is provided, answer using ONLY SELECTED_TEXT.
Do not use external knowledge.
If the answer is not present, respond clearly that the information is not available.
Always include a source citation.
```

## Functional Requirements

1. Upload and index book content with metadata
2. Retrieve top-k relevant chunks per query
3. Enforce strict selection-only answering when required
4. Generate concise, accurate responses
5. Attach citations to every answer
6. Secure API keys and protect user data

## Non-Functional Requirements

* **Latency:** < 2 seconds for retrieval initiation
* **Scalability:** Support multiple concurrent users
* **Reliability:** Stable indexing and querying
* **Security:** No API keys exposed to clients
* **Maintainability:** Clean, modular codebase

## Constraints

* Must use Qdrant Cloud Free Tier
* Must use OpenAI Agents/ChatKit SDKs
* Answers must be grounded strictly in provided text

## Risks & Mitigation

| Risk                       | Mitigation                                |
| -------------------------- | ----------------------------------------- |
| Hallucinated answers       | Strict prompt rules + context enforcement |
| Insufficient selected text | Clear refusal message                     |
| Latency issues             | Efficient chunking and retrieval          |
| Free tier limits           | Optimized embeddings and index size       |

## Acceptance Criteria

* 80%+ accuracy on evaluation Q&A set
* 100% citation coverage in responses
* Correct refusal in selection-only insufficiency cases
* Successful embedding inside a book viewer

## Deliverables

* FastAPI backend source code
* Qdrant collection configuration
* OpenAI Agent integration
* Embeddable frontend widget
* Documentation (README)
* Demo or test cases

## Success Definition

The project is successful when users can seamlessly ask questions within a book and receive accurate, citation-backed answers that are strictly derived from the book or their selected text, with no hallucinations or external information.

---

**Project Type:** Hackathon / Prototype
**Language:** English
**Status:** Ready for implementation

## Response snapshot

I have updated the constitution to version 2.0.0 to reflect the new project focus on a RAG chatbot. The new constitution is located at .specify/memory/constitution.md.

## Outcome

- ✅ Impact: The project constitution was updated to align with the new project: a RAG chatbot. This provides a new set of guiding principles for the development process.
- 🧪 Tests: none
- 📁 Files: .specify/memory/constitution.md
- 🔁 Next prompts: none
- 🧠 Reflection: The user provided a full project specification, which required a complete overhaul of the existing constitution. The new constitution is more aligned with the project's goals.

## Evaluation notes (flywheel)

- Failure modes observed: The `create-phr.sh` script failed to execute on Windows. The fallback mechanism of reading the template and creating the file manually was used.
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Investigate creating a PowerShell equivalent of the `create-phr.sh` script to avoid fallback.
