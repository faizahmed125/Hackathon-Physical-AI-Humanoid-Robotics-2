# Data Model: Embedded RAG Chatbot for Technical Books

**Feature**: RAG Chatbot Integration
**Date**: 2025-12-16
**Branch**: 003-rag-chatbot

## Entity Definitions

### Book
**Description**: Represents a book that has been ingested into the system
**Fields**:
- `id`: UUID (primary key) - unique identifier for the book
- `title`: String - title of the book
- `author`: String - author of the book
- `isbn`: String (optional) - ISBN identifier
- `created_at`: DateTime - timestamp when book was indexed
- `updated_at`: DateTime - timestamp of last update
- `status`: Enum ['pending', 'indexing', 'indexed', 'failed'] - current indexing status
- `chunk_count`: Integer - number of content chunks in the book
- `metadata`: JSON - additional book metadata

### ContentChunk
**Description**: Represents a segment of book content with vector embeddings
**Fields**:
- `id`: UUID (primary key) - unique identifier for the chunk
- `book_id`: UUID - foreign key to associated book
- `text`: String - the actual text content of the chunk
- `page_number`: Integer (optional) - page number where chunk appears
- `section_title`: String (optional) - title of the section containing this chunk
- `chunk_index`: Integer - sequential index of the chunk within the book
- `embedding`: Vector - OpenAI embedding vector (handled by Qdrant)
- `created_at`: DateTime - timestamp when chunk was created
- `metadata`: JSON - additional metadata about the chunk

### Query
**Description**: Represents a user question and system response
**Fields**:
- `id`: UUID (primary key) - unique identifier for the query
- `book_id`: UUID - foreign key to the book being queried
- `query_text`: String - the original user question
- `selected_text`: String (optional) - text selected by user (if in selection-only mode)
- `response_text`: String - the AI-generated response
- `sources`: Array of UUIDs - references to ContentChunk IDs used in response
- `mode`: Enum ['rag', 'selection_only'] - query mode used
- `created_at`: DateTime - timestamp when query was made
- `session_id`: UUID (optional) - session identifier for conversation history

### Session
**Description**: Represents a user interaction session
**Fields**:
- `id`: UUID (primary key) - unique identifier for the session
- `book_id`: UUID - foreign key to the book being used
- `user_id`: String (optional) - identifier for the user
- `created_at`: DateTime - timestamp when session started
- `updated_at`: DateTime - timestamp of last activity
- `metadata`: JSON - additional session metadata

## Relationships

- **Book** 1-to-many **ContentChunk**: Each book contains multiple content chunks
- **Book** 1-to-many **Query**: Each book can have multiple queries made against it
- **Book** 1-to-many **Session**: Each book can have multiple user sessions
- **Query** many-to-many **ContentChunk**: Each query can reference multiple content chunks as sources
- **Session** 1-to-many **Query**: Each session can contain multiple queries

## Validation Rules

### Book Entity
- Title must be non-empty
- Status must be one of the defined enum values
- Chunk count must be non-negative

### ContentChunk Entity
- Text must be non-empty
- Book_id must reference an existing book
- Chunk_index must be non-negative
- Page_number must be positive if provided

### Query Entity
- Query_text must be non-empty
- Book_id must reference an existing book
- Mode must be one of the defined enum values
- Selected_text, if provided, must be non-empty

### Session Entity
- Book_id must reference an existing book

## State Transitions

### Book Status Transitions
- `pending` → `indexing`: When ingestion process starts
- `indexing` → `indexed`: When ingestion completes successfully
- `indexing` → `failed`: When ingestion encounters an error

## Constraints

- Book titles must be unique within the system
- Content chunks must not exceed 2000 characters to maintain embedding quality
- Queries are rate-limited to 60 per minute per IP address
- All responses must have at least one source chunk referenced
- Selection-only mode queries must have non-empty selected_text field

## Indexing Strategy

- Book ID for fast book lookups
- Content chunk text for full-text search capabilities
- Created_at timestamps for time-based queries
- Vector embeddings managed by Qdrant for semantic search