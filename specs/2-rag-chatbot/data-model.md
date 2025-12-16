# Data Model: RAG Chatbot

## Book Content Entity
- **id**: UUID (primary key)
- **title**: String (book title)
- **author**: String (author name)
- **content**: Text (book content)
- **metadata**: JSON (additional book information)
- **created_at**: DateTime
- **updated_at**: DateTime

## Text Chunk Entity
- **id**: UUID (primary key)
- **book_id**: UUID (foreign key to Book Content)
- **content**: Text (chunked book content)
- **chunk_index**: Integer (order of chunk in book)
- **page_number**: Integer (original page number)
- **chapter**: String (chapter name/number)
- **vector_embedding**: Vector (Qdrant embedding ID)
- **created_at**: DateTime

## Query Entity
- **id**: UUID (primary key)
- **user_query**: Text (original user question)
- **selected_text**: Text (optional user-selected text)
- **context_used**: Text (retrieved context from vector DB)
- **response**: Text (AI-generated response)
- **citation**: String (source citation)
- **created_at**: DateTime
- **session_id**: String (to track conversation context)