# Quickstart Guide: Embedded RAG Chatbot for Technical Books

**Feature**: RAG Chatbot Integration
**Date**: 2025-12-16
**Branch**: 003-rag-chatbot

## Prerequisites

- Python 3.11+
- Node.js 18+ (for Docusaurus site)
- OpenAI API key
- Qdrant Cloud account and API key
- Neon Serverless Postgres account and connection string

## Setup Instructions

### 1. Environment Configuration

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your_openai_api_key_here
QDRANT_URL=your_qdrant_cluster_url
QDRANT_API_KEY=your_qdrant_api_key
NEON_DATABASE_URL=your_neon_database_connection_string
DEBUG=false
HOST=0.0.0.0
PORT=8000
```

### 2. Backend Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Install specific dependencies for the RAG chatbot:
```bash
pip install fastapi uvicorn pydantic openai qdrant-client python-dotenv psycopg2-binary
```

3. Run database migrations (if using Neon Postgres):
```bash
# Run any necessary database setup commands
```

4. Start the backend server:
```bash
cd backend
python -m src.main
```

The backend API will be available at `http://localhost:8000`

### 3. Frontend Integration

1. Copy the widget files to your Docusaurus static directory:
```bash
# Copy frontend files to Docusaurus static directory
cp frontend/chat_widget.js book-site/static/rag-chatbot/
cp frontend/api_client.js book-site/static/rag-chatbot/
cp frontend/init_widget.js book-site/static/rag-chatbot/
```

2. Update your Docusaurus configuration (`docusaurus.config.ts`) to include the widget scripts:

```javascript
module.exports = {
  // ... existing config
  scripts: [
    // ... existing scripts
    {
      src: '/rag-chatbot/api_client.js',
      defer: true,
    },
    {
      src: '/rag-chatbot/chat_widget.js',
      defer: true,
    },
    {
      src: '/rag-chatbot/init_widget.js',
      defer: true,
    }
  ],
  // ... rest of config
};
```

3. Add CSS for the widget in your custom CSS file:
```css
/* RAG Chatbot Widget Styles */
#rag-chatbot-widget {
  position: fixed;
  bottom: 20px;
  right: 20px;
  z-index: 10000;
  width: 380px;
  max-height: 600px;
  display: flex;
  flex-direction: column;
  border-radius: 12px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
  background: white;
  overflow: hidden;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* Additional widget styles... */
```

### 4. Book Ingestion

1. Upload your book to the system:
```bash
curl -X POST "http://localhost:8000/api/v1/index" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@path/to/your/book.pdf" \
  -F "title=Your Book Title" \
  -F "author=Author Name"
```

2. Wait for the indexing process to complete (check status via API)

### 5. Testing the Integration

1. Start both backend and Docusaurus servers:
```bash
# Terminal 1: Backend
cd backend
python -m src.main

# Terminal 2: Docusaurus
cd book-site
npm run start
```

2. Navigate to your book site and test the chatbot widget

## API Endpoints

- `GET /` - Health check
- `GET /health` - System health status
- `POST /api/v1/index` - Upload and index a book
- `POST /api/v1/query` - Query the RAG system
  - Parameters: `query` (required), `selected_text` (optional), `book_id` (required)

## Troubleshooting

### Common Issues

1. **Widget not appearing on page**
   - Verify scripts are properly loaded in Docusaurus config
   - Check browser console for JavaScript errors
   - Ensure static files are in the correct directory

2. **API requests failing**
   - Verify environment variables are set correctly
   - Check that Qdrant Cloud and Neon connections are working
   - Confirm OpenAI API key has proper permissions

3. **No responses from chatbot**
   - Verify book has been properly indexed
   - Check that queries are within the book's content scope
   - Review server logs for errors

### Development Tips

- Set `DEBUG=true` in your `.env` for more verbose logging
- Use the `/health` endpoint to verify system status
- Monitor token usage with OpenAI and Qdrant Cloud to stay within free tier limits