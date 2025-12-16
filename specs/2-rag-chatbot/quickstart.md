# Quickstart Guide: RAG Chatbot

## Prerequisites
- Python 3.8+
- OpenAI API key
- Qdrant Cloud account and API key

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
   uvicorn src.main:app --reload
   ```

2. Index a book:
   ```bash
   curl -X POST http://localhost:8000/index -F "file=@path/to/book.pdf"
   ```

3. Query the chatbot:
   ```bash
   curl -X POST http://localhost:8000/query -H "Content-Type: application/json" \
   -d '{"query": "What is the main theme of the book?", "selected_text": ""}'
   ```

## Frontend Integration

Include the JavaScript widget in your book viewer:
```html
<script src="path/to/chat-widget.js"></script>
<div id="rag-chatbot"></div>
```

## Testing

Run the test suite:
```bash
pytest tests/
```

## Deployment

For production deployment:
1. Set appropriate environment variables
2. Use a production ASGI server like gunicorn
3. Ensure Qdrant Cloud connection is properly configured