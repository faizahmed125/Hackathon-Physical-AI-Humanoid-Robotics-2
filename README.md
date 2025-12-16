# RAG Chatbot for Embedded Book Content

This project implements a Retrieval-Augmented Generation (RAG) chatbot that can be embedded within published books to answer user questions based on the book's content.

## Features

- **RAG-based Question Answering**: Answers questions based on indexed book content
- **Selection-only Mode**: Answers questions exclusively from user-selected text
- **Citation Generation**: Provides citations for all answers
- **Refusal Behavior**: Explicitly refuses to answer when information is not available
- **FastAPI Backend**: Robust and performant API backend
- **Embeddable Frontend**: JavaScript widget for book integration

## Tech Stack

- **Backend**: FastAPI (Python)
- **LLM Orchestration**: OpenAI Agents / ChatKit SDKs
- **Vector Database**: Qdrant Cloud (Free Tier)
- **Embeddings**: OpenAI embedding models
- **Frontend**: JavaScript embeddable widget

## Setup

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <repository-name>
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## Running the Application

1. Start the backend server:
   ```bash
   python src/main.py
   # Or with uvicorn: uvicorn src.main:app --reload
   ```

2. The API will be available at `http://localhost:8000`

## API Endpoints

- `GET /health`: Health check endpoint
- `POST /index`: Index a book for RAG
- `POST /query`: Query the RAG chatbot

## Architecture

The system consists of:
- **Frontend**: JavaScript widget embedded in the book viewer
- **Backend**: FastAPI application handling requests
- **LLM Orchestration**: OpenAI Agents/ChatKit SDKs for interactions
- **Vector Database**: Qdrant Cloud for storing and retrieving text embeddings

## Contributing

Please follow the task breakdown in `specs/2-rag-chatbot/tasks.md` for development guidelines.