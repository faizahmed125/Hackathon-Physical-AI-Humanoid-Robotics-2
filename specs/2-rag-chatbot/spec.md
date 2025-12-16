# Technical Specification: Retrieval-Augmented Generation (RAG) Chatbot

## 1. Project Overview

### 1.1. Purpose
To build an intelligent, reliable, and user-friendly RAG chatbot embedded within a published book. The chatbot will enable readers to ask questions and receive accurate, context-aware answers strictly derived from the book’s content or from user-selected text.

### 1.2. Intended Users
The primary users are readers of the published book who want to quickly find, understand, or contextualize information within the text.

## 2. Goals and Objectives

### 2.1. Primary Goals (Functional)
- Develop a RAG chatbot integrated into a published book.
- Ensure the chatbot answers questions using only indexed book content.
- Implement a strict selection-only mode where answers are generated exclusively from user-selected text.
- Provide transparent citations (page, chapter, paragraph, or selected text).

### 2.2. Secondary Goals (Quality, Safety, Usability)
- Prevent hallucinations and the use of external knowledge.
- Deliver a scalable, secure, and low-latency system suitable for real-world use.
- Ensure the chatbot is easy to use and understand for non-technical users.

## 3. System Architecture

### 3.1. High-Level Component Diagram
- **Frontend:** A JavaScript widget embedded in the book viewer. It will be implemented as a floating button that opens a chat interface.
- **Backend:** A FastAPI application that handles requests from the frontend.
- **LLM Orchestration:** OpenAI Agents/ChatKit SDKs to manage interactions with the language model.
- **Vector Database:** Qdrant Cloud to store and retrieve text embeddings.

### 3.2. Responsibilities of Each Component
- **Frontend:** Captures user queries and selected text, displays answers and citations, and manages the user interface.
- **Backend:** Receives requests from the frontend, orchestrates the RAG pipeline, and returns answers to the frontend.
- **LLM Orchestration:** Formats prompts, interacts with the OpenAI API, and enforces constraints.
- **Vector Database:** Stores vector embeddings of the book's content and performs similarity searches.

### 3.3. Data Flow
1. User enters a query or selects text in the frontend widget.
2. Frontend sends a request to the backend API.
3. Backend retrieves relevant text chunks from the Qdrant vector database (if not in selection-only mode).
4. Backend uses the OpenAI Agents/ChatKit SDKs to generate an answer based on the retrieved context or selected text.
5. Backend returns the answer and citation to the frontend.
6. Frontend displays the answer and citation to the user.

## 4. Technology Stack
- **Backend:** FastAPI (Python)
- **LLM Orchestration:** OpenAI Agents / ChatKit SDKs
- **Vector Database:** Qdrant Cloud (Free Tier)
- **Embeddings:** OpenAI embedding models
- **Frontend:** JavaScript embeddable widget

## 5. Functional Requirements
- **Book Ingestion and Indexing:** The system must be able to ingest book content. For the initial implementation, PDF will be the prioritized format. Support for other formats (ePub, HTML, text) may be considered in future iterations.
- **Vector Embedding and Storage:** The system must generate vector embeddings for text chunks and store them in Qdrant.
- **Default RAG-based Question Answering:** The system must answer questions based on the retrieved context from the vector database.
- **Mandatory Selection-only Question Answering Mode:** The system must answer questions based only on the user-selected text when this mode is active.
- **Citation Generation:** The system must provide a citation for every answer. The citation format will be determined by extracting it from the source document metadata.
- **Explicit Refusal Behavior:** The system must explicitly refuse to answer when the information is not available in the provided context.

## 6. Prompt & Constraint Enforcement
- **CONTEXT vs SELECTED_TEXT:** The system must use `SELECTED_TEXT` if it is provided, otherwise it must use `CONTEXT`.
- **Prohibition of External Knowledge:** The system must not use any external knowledge to answer questions.
- **Mandatory Citations:** The system must provide a citation for every answer.
- **Priority Rules:** Selection-only mode overrides retrieval.

## 7. API Specification
### 7.1. Indexing Endpoints
- `POST /index`: An endpoint to ingest and index a book.
  - Request body: `{ "file_path": "path/to/book.pdf" }`
  - Response: `{ "message": "Book indexed successfully" }`

### 7.2. Query Endpoint
- `POST /query`: An endpoint to ask a question.
  - Request body: `{ "query": "What is the main theme of the book?", "selected_text": "Optional selected text" }`
  - Response: `{ "answer": "The main theme of the book is...", "citation": "Chapter 3, Page 45" }`

### 7.3. Error Handling
- The API will return appropriate HTTP status codes and error messages for invalid requests or server errors.

## 8. Non-Functional Requirements
- **Performance:** The system should have a p95 latency of less than 2 seconds for a query.
- **Scalability:** The system should be able to handle multiple concurrent users.
- **Security:** The system must protect user data and API keys.
- **Reliability:** The system should be reliable and available.
- **Maintainability:** The code should be clean, modular, and easy to maintain.

## 9. Constraints
- **Free-tier limitations:** The system must work within the limitations of the Qdrant Cloud Free Tier.
- **Technology lock-ins:** The system is locked into using OpenAI and Qdrant.
- **Data access restrictions:** The system can only access the content of the indexed book.

## 10. Testing and Validation
- **Required test categories:** Unit tests, integration tests, and end-to-end tests.
- **Acceptance criteria:**
    - 80%+ accuracy on an evaluation Q&A set.
    - 100% citation coverage in responses.
    - Correct refusal in selection-only insufficiency cases.
    - Successful embedding inside a book viewer.
- **Failure and refusal test cases:** Tests will be created to ensure the system correctly refuses to answer when the information is not available.

## 11. Deliverables
- FastAPI backend source code
- Qdrant collection configuration
- OpenAI Agent integration
- Embeddable frontend widget
- Documentation (README)
- Demo or test cases

## 12. Completion Definition
The project is successful when users can seamlessly ask questions within a book and receive accurate, citation-backed answers that are strictly derived from the book or their selected text, with no hallucinations or external information.

## Clarifications

### Session 2025-12-15
- Q: For the prototype, which book format is the highest priority?
  - A: PDF
- Q: How should the citation format be determined?
  - A: Extract from source document metadata
- Q: How should the frontend widget be integrated into the book viewer?
  - A: A floating button that opens a chat interface
- Q: What is the target for p95 latency for a query?
  - A: < 2 seconds
