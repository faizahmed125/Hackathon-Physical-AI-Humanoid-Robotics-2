from fastapi import APIRouter, HTTPException
from typing import Optional
import uuid

from ..models.book_content import QueryRequest, QueryResponse
from ..services.retrieval import RetrievalService
from ..services.llm_service import LLMService

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def query_book(query_request: QueryRequest):
    """
    Query the RAG chatbot to get answers from indexed book content
    """
    try:
        # Initialize services
        retrieval_service = RetrievalService()
        llm_service = LLMService()

        # Check if selection-only mode is active
        if query_request.selected_text and query_request.selected_text.strip():
            # Use selection-only mode
            answer, sources = await llm_service.get_answer_from_selected_text(
                query=query_request.query,
                selected_text=query_request.selected_text
            )
            mode_used = "selection-only"
        else:
            # Use default RAG mode
            # Retrieve relevant chunks from the vector database
            if query_request.book_id:
                collection_name = f"book_{query_request.book_id}"
            else:
                # If no specific book ID is provided, we might search across all books
                # For now, raise an error since we need a specific book
                raise HTTPException(status_code=400, detail="Book ID is required for RAG queries")

            retrieved_chunks = await retrieval_service.retrieve_relevant_chunks(
                collection_name=collection_name,
                query=query_request.query,
                limit=query_request.max_results
            )

            # Generate answer using the retrieved chunks
            answer, sources = await llm_service.get_answer_from_context(
                query=query_request.query,
                context_chunks=retrieved_chunks
            )
            mode_used = "rag"

        # Create citation based on sources
        citation = "Based on provided text" if mode_used == "selection-only" else f"Based on {len(sources)} book sections"

        return QueryResponse(
            answer=answer,
            citation=citation,
            mode_used=mode_used,
            sources=sources
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@router.post("/query-with-book-id/{book_id}", response_model=QueryResponse)
async def query_book_by_id(book_id: str, query_request: QueryRequest):
    """
    Query a specific book by its ID
    """
    try:
        # Validate book_id format
        uuid.UUID(book_id)

        # Set the book_id in the query request
        query_request.book_id = uuid.UUID(book_id)

        # Call the main query function
        return await query_book(query_request)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid book ID format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")