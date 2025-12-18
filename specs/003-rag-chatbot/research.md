# Research Document: Embedded RAG Chatbot for Technical Books

**Feature**: RAG Chatbot Integration
**Date**: 2025-12-16
**Branch**: 003-rag-chatbot

## Decision Log

### Decision: Technology Stack Selection
**Rationale**: Selected FastAPI for backend due to excellent async support and OpenAPI integration, Qdrant Cloud for vector storage due to free tier availability and Python SDK, OpenAI for embeddings due to quality and integration, Neon Postgres for metadata due to serverless free tier, and vanilla JavaScript for frontend widget to ensure broad compatibility with Docusaurus sites.
**Alternatives considered**:
- Backend: Flask, Django, Express.js - FastAPI chosen for async performance and built-in documentation
- Vector DB: Pinecone, Weaviate, Chroma - Qdrant chosen for generous free tier and Python integration
- LLM/Embeddings: Hugging Face, Anthropic, Self-hosted - OpenAI chosen for reliability and quality
- Frontend: React widget, Vue component, Vanilla JS - Vanilla JS chosen for universal compatibility

### Decision: Architecture Pattern
**Rationale**: Chose microservice-like architecture with separate backend API and frontend widget to allow independent scaling and clear separation of concerns. Backend handles all complex RAG processing while frontend provides seamless user experience.
**Alternatives considered**:
- Monolithic approach - rejected for lack of separation of concerns
- Full client-side processing - rejected for security and performance limitations
- Serverless functions - rejected for cold start issues and complexity

### Decision: Selection-Only Mode Implementation
**Rationale**: Implemented selection-only mode as a parameter in the query endpoint that takes precedence over general RAG retrieval. When selected_text is provided, the system uses only that context for generating responses.
**Alternatives considered**:
- Separate endpoint - rejected for API complexity
- Different service - rejected for unnecessary complexity
- Frontend-only handling - rejected for security concerns

### Decision: Content Grounding Enforcement
**Rationale**: Implemented strict content grounding by designing the system to only access book content stored in the vector database. No external APIs or web access is integrated, ensuring responses are always grounded in book content.
**Alternatives considered**:
- External knowledge access with filtering - rejected as it violates the core requirement
- Hybrid approach - rejected as it would allow external knowledge usage

### Decision: Rate Limiting Strategy
**Rationale**: Implemented 60 requests per minute per IP to prevent abuse while allowing reasonable usage for readers. This aligns with common API rate limiting practices and free tier constraints.
**Alternatives considered**:
- No rate limiting - rejected for security concerns
- Per-user authentication - rejected for complexity in hackathon scope
- Higher/lower limits - 60/min chosen as reasonable middle ground

### Decision: Error Handling for Missing Information
**Rationale**: System is designed to explicitly refuse answering when required information is not in book content, rather than hallucinating. This is enforced through the LLM service design to check content relevance before generating responses.
**Alternatives considered**:
- Attempt to answer with partial information - rejected as it violates grounding requirements
- Redirect to external resources - rejected as it violates no-external-knowledge requirement
- Suggest related content - rejected as it could lead to hallucination

## Research Findings

### Qdrant Cloud Free Tier Limitations
- Maximum 100,000 vectors
- 5GB storage
- Sufficient for most technical books when properly chunked
- Good Python SDK available with full feature support

### OpenAI API Integration Patterns
- Embedding models (text-embedding-ada-002) most cost-effective for RAG
- GPT models suitable for response generation with proper context
- Proper error handling required for rate limits and availability

### Docusaurus Integration Approaches
- Static asset injection via docusaurus.config.js
- Global script injection for widget availability across all pages
- CSS customization support for widget styling
- Text selection API for selection-only mode

### Security Considerations
- Input sanitization critical for preventing injection attacks
- Rate limiting essential for preventing API abuse
- Authentication may be needed for production but optional for prototype
- CORS configuration important for frontend-backend communication

### Performance Optimization
- Vector pre-computation during indexing phase
- Caching for frequently accessed content
- Asynchronous processing for better user experience
- Proper chunking strategy to balance retrieval accuracy and performance