# Agent Context: RAG Chatbot Project

## Technologies Used

### Backend Technologies
- **FastAPI**: Modern, fast web framework for building APIs with Python 3.7+ based on standard Python type hints
- **Pydantic**: Data validation and settings management using Python type annotations
- **OpenAI API**: Provides access to GPT models for natural language processing and generation
- **Qdrant**: Vector similarity search engine with extended filtering support
- **Neon**: Serverless PostgreSQL, designed to be the world's most advanced serverless PostgreSQL database
- **Python-dotenv**: Reads key-value pairs from a .env file and can set them as environment variables

### Frontend Technologies
- **Vanilla JavaScript**: Pure JavaScript without any frameworks for maximum compatibility
- **Docusaurus**: Static site generator for documentation and books
- **CSS**: Cascading Style Sheets for styling the chatbot widget

### Architecture Patterns
- **RAG (Retrieval-Augmented Generation)**: Combines information retrieval with text generation to provide contextually relevant responses
- **Microservice Architecture**: Separation of backend API and frontend widget for clear concerns
- **Vector Embeddings**: Mathematical representations of text used for semantic similarity search
- **RESTful APIs**: Design convention for building APIs that use HTTP requests to access and manipulate data

## Domain Concepts

### Selection-Only Mode
A special query mode where the system answers questions strictly from user-selected text on the page, ignoring the broader book content.

### Content Grounding
The requirement that all responses must be based solely on the provided book content or selected text, with no external knowledge usage.

### Text Chunking
The process of dividing book content into smaller segments for vectorization and efficient retrieval.

### Semantic Search
Search based on the meaning and context of words rather than just keyword matching.

## Constraints and Limitations

- Qdrant Cloud Free Tier: Limited to 100K vectors and 5GB storage
- Neon Serverless Postgres Free Tier: Limited resources and connections
- No external knowledge usage: System must answer only from book content
- Rate limiting: Maximum 60 requests per minute per IP address
- Citation requirement: All responses must include proper source citations