from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import os
import asyncio
from contextlib import asynccontextmanager
import asyncpg
from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformer
import uuid
import json
from datetime import datetime
import uvicorn
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
NEON_DB_URL = os.getenv("NEON_DB_URL", "postgresql://user:password@localhost:5432/rag_db")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", None)

# Initialize the sentence transformer model for embeddings
model = SentenceTransformer('all-MiniLM-L6-v2')

class QueryRequest(BaseModel):
    query: str
    selected_text: str = ""
    book_id: Optional[str] = None
    max_results: int = 5

class QueryResponse(BaseModel):
    answer: str
    citation: Optional[str] = None
    sources: List[dict] = []

class IndexRequest(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize connections
    logger.info("Initializing connections...")

    # Initialize Qdrant client
    app.state.qdrant_client = QdrantClient(
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
        prefer_grpc=False
    )

    # Initialize Neon Postgres connection pool
    app.state.db_pool = await asyncpg.create_pool(NEON_DB_URL)

    # Create collections if they don't exist
    try:
        app.state.qdrant_client.get_collection("book_content")
    except:
        app.state.qdrant_client.create_collection(
            collection_name="book_content",
            vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
        )
        logger.info("Created 'book_content' collection in Qdrant")

    yield

    # Cleanup
    await app.state.db_pool.close()

app = FastAPI(
    title="RAG Chatbot API",
    description="API for RAG-based chatbot for Physical AI & Humanoid Robotics book",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/v1/query")
async def query_book(request: QueryRequest):
    try:
        # Generate embedding for the query
        query_embedding = model.encode(request.query).tolist()

        # Search in Qdrant for relevant content
        search_results = app.state.qdrant_client.search(
            collection_name="book_content",
            query_vector=query_embedding,
            limit=request.max_results,
            with_payload=True
        )

        # Format results
        relevant_content = []
        for result in search_results:
            if result.payload:
                relevant_content.append({
                    "content": result.payload.get("content", ""),
                    "chapter": result.payload.get("chapter", ""),
                    "section": result.payload.get("section", ""),
                    "difficulty": result.payload.get("difficulty", ""),
                    "score": result.score
                })

        if not relevant_content:
            # If no content found, return a default response
            return QueryResponse(
                answer="I couldn't find relevant information in the Physical AI & Humanoid Robotics book to answer your question. Please try rephrasing your question or check if the content exists in the book.",
                citation="No specific citation available",
                sources=[]
            )

        # Generate a response based on the relevant content
        # In a real implementation, you would use an LLM to generate the response
        # For now, we'll create a simple response

        # Find the most relevant content
        most_relevant = max(relevant_content, key=lambda x: x['score'])

        # Generate response
        answer = f"Based on the Physical AI & Humanoid Robotics curriculum, here's what I found: {most_relevant['content'][:500]}..."

        # Create citation
        citation = f"Source: Chapter '{most_relevant['chapter']}', Section '{most_relevant['section']}'"

        # Store the query in the database for analytics
        query_id = str(uuid.uuid4())
        await app.state.db_pool.execute(
            """
            INSERT INTO queries (id, query, response, timestamp, book_id)
            VALUES ($1, $2, $3, $4, $5)
            """,
            query_id, request.query, answer, datetime.now(), request.book_id
        )

        return QueryResponse(
            answer=answer,
            citation=citation,
            sources=relevant_content[:2]  # Return top 2 sources
        )

    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.post("/api/v1/index")
async def index_book(file: UploadFile = File(...), title: Optional[str] = None, author: Optional[str] = None):
    try:
        # Read file content
        content = await file.read()
        text_content = content.decode('utf-8')

        # In a real implementation, you would parse the book content,
        # chunk it appropriately, and store embeddings in Qdrant
        # For this example, we'll simulate the process

        # Create document ID
        doc_id = str(uuid.uuid4())

        # For demonstration, let's just create a simple embedding for the whole text
        # In reality, you'd want to chunk the book content into smaller pieces
        chunks = []
        chunk_size = 500  # characters

        for i in range(0, len(text_content), chunk_size):
            chunk = text_content[i:i+chunk_size]
            chunk_embedding = model.encode(chunk).tolist()

            chunks.append({
                "id": str(uuid.uuid4()),
                "content": chunk,
                "chapter": f"Chapter {i//chunk_size + 1}",
                "section": f"Section {(i % 1000)//100 + 1}",
                "difficulty": "intermediate",
                "book_id": doc_id
            })

        # Store embeddings in Qdrant
        points = []
        for chunk in chunks:
            points.append(
                models.PointStruct(
                    id=uuid.uuid4(),
                    vector=chunk['embedding'] if 'embedding' in chunk else model.encode(chunk['content']).tolist(),
                    payload={
                        "content": chunk['content'],
                        "chapter": chunk['chapter'],
                        "section": chunk['section'],
                        "difficulty": chunk['difficulty'],
                        "book_id": chunk['book_id']
                    }
                )
            )

        app.state.qdrant_client.upsert(
            collection_name="book_content",
            points=points
        )

        # Store book metadata in Neon Postgres
        await app.state.db_pool.execute(
            """
            INSERT INTO books (id, title, author, file_name, upload_date, status)
            VALUES ($1, $2, $3, $4, $5, $6)
            """,
            doc_id, title or "Unknown Title", author or "Unknown Author",
            file.filename, datetime.now(), "indexed"
        )

        return {
            "book_id": doc_id,
            "title": title,
            "chunks_indexed": len(chunks),
            "status": "success"
        }

    except Exception as e:
        logger.error(f"Error indexing book: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error indexing book: {str(e)}")

@app.get("/api/v1/index-status/{book_id}")
async def get_index_status(book_id: str):
    try:
        # Check if book exists in database
        row = await app.state.db_pool.fetchrow(
            "SELECT * FROM books WHERE id = $1", book_id
        )

        if not row:
            raise HTTPException(status_code=404, detail="Book not found")

        return {
            "book_id": book_id,
            "title": row['title'],
            "status": row['status'],
            "upload_date": row['upload_date'],
            "chunks_count": row.get('chunks_count', 0)
        }

    except Exception as e:
        logger.error(f"Error getting index status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting index status: {str(e)}")

# Initialize database tables
async def init_db():
    """Initialize database tables if they don't exist"""
    pool = await asyncpg.create_pool(NEON_DB_URL)

    async with pool.acquire() as conn:
        # Create books table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT,
                file_name TEXT,
                upload_date TIMESTAMP,
                status TEXT,
                chunks_count INTEGER DEFAULT 0
            )
        """)

        # Create queries table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS queries (
                id TEXT PRIMARY KEY,
                query TEXT NOT NULL,
                response TEXT,
                timestamp TIMESTAMP,
                book_id TEXT
            )
        """)

    await pool.close()

if __name__ == "__main__":
    # Initialize database tables
    asyncio.run(init_db())

    # Run the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )