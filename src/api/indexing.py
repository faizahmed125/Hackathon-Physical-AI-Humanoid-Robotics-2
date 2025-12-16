from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from typing import Optional
import uuid
from datetime import datetime
import tempfile
import os

from ..models.book_content import BookIngestionRequest, BookIngestionResponse
from ..services.book_ingestion import BookIngestionService
from ..config import settings

router = APIRouter()


@router.post("/index", response_model=BookIngestionResponse)
async def index_book(
    file: UploadFile = File(...),
    title: str = None,
    author: str = None
):
    """
    Index a book for RAG by uploading a file
    """
    try:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")

        # Create a temporary file to save the uploaded content
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        try:
            # Generate a unique book ID
            book_id = uuid.uuid4()

            # Set default title and author if not provided
            if not title:
                title = file.filename.replace('.pdf', '')
            if not author:
                author = "Unknown"

            # Initialize the ingestion service and process the book
            ingestion_service = BookIngestionService()
            total_chunks = await ingestion_service.ingest_book(
                book_id=book_id,
                title=title,
                author=author,
                file_path=temp_file_path
            )

            return BookIngestionResponse(
                book_id=book_id,
                title=title,
                total_chunks=total_chunks,
                message=f"Book '{title}' indexed successfully with {total_chunks} chunks"
            )
        finally:
            # Clean up the temporary file
            os.unlink(temp_file_path)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@router.post("/index-url")
async def index_book_from_url(book_request: BookIngestionRequest):
    """
    Index a book from a URL or file path
    """
    try:
        book_id = uuid.uuid4()

        # Initialize the ingestion service and process the book
        ingestion_service = BookIngestionService()
        total_chunks = await ingestion_service.ingest_book_from_url(
            book_id=book_id,
            title=book_request.title,
            author=book_request.author,
            file_url_or_path=book_request.filename  # Using filename field to store URL/path
        )

        return BookIngestionResponse(
            book_id=book_id,
            title=book_request.title,
            total_chunks=total_chunks,
            message=f"Book '{book_request.title}' indexed successfully with {total_chunks} chunks"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error indexing book: {str(e)}")


@router.get("/index-status/{book_id}")
async def get_indexing_status(book_id: str):
    """
    Get the indexing status for a specific book
    """
    try:
        from uuid import UUID
        book_uuid = UUID(book_id)
        collection_name = f"book_{book_uuid}"

        ingestion_service = BookIngestionService()
        indexed_count = ingestion_service.qdrant_manager.count_points(collection_name)

        return {
            "book_id": book_id,
            "status": "completed" if indexed_count > 0 else "not_found",
            "indexed_chunks": indexed_count,
            "message": f"Book has {indexed_count} indexed chunks"
        }
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid book ID format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking indexing status: {str(e)}")