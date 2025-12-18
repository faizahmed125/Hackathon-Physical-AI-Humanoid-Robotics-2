<!--
Sync Impact Report:
- Version change: 1.0.0 → 1.1.0
- Modified principles: None (new constitution)
- Added sections: All principles and sections for RAG Chatbot project
- Removed sections: None
- Templates requiring updates: N/A (new constitution)
- Follow-up TODOs: None
-->
# Physical AI & Humanoid Robotics RAG Chatbot Constitution

## Core Principles

### Strict Content Grounding
The RAG chatbot MUST answer ONLY from provided book context or selected text. Never use external knowledge, guess, or infer missing information. When information is not available in the provided context, clearly refuse to answer. This ensures accuracy and prevents hallucinations in technical content.

### Citation Requirement
Every response from the chatbot MUST include a proper citation. No citation means no answer is provided. This ensures transparency and allows users to verify information sources within the book content.

### Selection-Only Mode Priority
When users provide selected text, the chatbot MUST prioritize answering from that specific text over general RAG retrieval. This mode takes precedence over default RAG behavior to ensure precise, context-bound responses.

### Technical Accuracy Over Helpfulness
Accuracy is more important than helpfulness. The chatbot is a retrieval-grounded book assistant, not a general assistant. It must prioritize correctness of information over being perceived as helpful when the required information is not available.

### Embodied Intelligence Focus
All content and responses must maintain focus on Physical AI & Humanoid Robotics - embodied intelligence in the physical world. Technical discussions should center on real-world implementation, sensorimotor integration, and physical interaction challenges.

### Docusaurus Integration
The RAG chatbot must be seamlessly integrated into the Docusaurus-based book platform. The user experience should be smooth with floating widget interface, proper styling, and responsive design across all book pages.

## Technical Requirements

### API Architecture
Backend must use FastAPI with proper endpoints for book indexing, query processing, and health checks. Vector database integration with Qdrant for efficient similarity search. OpenAI API integration for embedding generation and LLM responses.

### Security & Rate Limiting
Implement proper authentication, rate limiting (60 requests per minute per IP), input sanitization, and comprehensive logging. All API endpoints must be secured appropriately with rate limiting to prevent abuse.

### Frontend Integration
JavaScript widget must be embedded in all book pages with proper initialization sequence. Text selection capture functionality must work across all content. Widget must be responsive and accessible.

## Development Workflow

### Test-Driven Development
All features must follow TDD approach: write tests first, ensure they fail, then implement functionality. Unit tests for all core services, integration tests for API endpoints, and end-to-end tests for complete RAG functionality.

### Code Quality Standards
All code must follow clean architecture principles with clear separation of concerns. Services, models, and API layers must be properly separated. Proper error handling and logging throughout the application.

## Governance

The RAG chatbot must strictly adhere to content grounding rules. Any deviation from answering only from book content or selected text is a violation of this constitution. All responses must include proper citations. The chatbot is not a general assistant but a retrieval-grounded book assistant focused on Physical AI & Humanoid Robotics content.

**Version**: 1.1.0 | **Ratified**: 2025-12-16 | **Last Amended**: 2025-12-16
