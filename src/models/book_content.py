from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID, uuid4


class BookBase(BaseModel):
    title: str
    author: str
    description: Optional[str] = None
    language: Optional[str] = "en"
    metadata: Optional[Dict[str, Any]] = None


class BookCreate(BookBase):
    pass


class Book(BookBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TextChunkBase(BaseModel):
    book_id: UUID
    content: str
    chunk_index: int
    page_number: Optional[int] = None
    chapter: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class TextChunkCreate(TextChunkBase):
    pass


class TextChunk(TextChunkBase):
    id: UUID
    embedding_id: Optional[str] = None  # ID in vector database
    created_at: datetime

    class Config:
        from_attributes = True


class BookIngestionRequest(BaseModel):
    filename: str
    title: str
    author: str
    description: Optional[str] = None


class BookIngestionResponse(BaseModel):
    book_id: UUID
    title: str
    total_chunks: int
    message: str


class QueryRequest(BaseModel):
    query: str
    selected_text: Optional[str] = ""
    book_id: Optional[UUID] = None
    max_results: Optional[int] = 5


class QueryResponse(BaseModel):
    answer: str
    citation: str
    mode_used: str  # "rag" or "selection-only"
    sources: List[Dict[str, Any]]  # List of source information
    confidence: Optional[float] = None