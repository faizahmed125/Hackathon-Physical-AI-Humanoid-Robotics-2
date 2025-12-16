from typing import List, Dict, Any, Tuple, Optional
import logging
from src.services.retrieval import RetrievalService
from src.services.llm_service import LLMService
from src.models.book_content import QueryRequest, QueryResponse
from src.config import settings
import uuid

logger = logging.getLogger(__name__)


class QueryService:
    def __init__(self):
        self.retrieval_service = RetrievalService()
        self.llm_service = LLMService()

    async def process_query(self, query_request: QueryRequest) -> QueryResponse:
        """
        Process a query request, handling both RAG and selection-only modes

        Args:
            query_request: The query request with all parameters

        Returns:
            QueryResponse with the answer and metadata
        """
        # Determine which mode to use
        if self.is_selection_only_mode(query_request):
            return await self._process_selection_only_query(query_request)
        else:
            return await self._process_rag_query(query_request)

    def is_selection_only_mode(self, query_request: QueryRequest) -> bool:
        """
        Determine if the query should use selection-only mode

        Args:
            query_request: The query request

        Returns:
            True if selection-only mode should be used, False otherwise
        """
        # Selection-only mode is active when selected_text is provided and not empty
        return bool(query_request.selected_text and query_request.selected_text.strip())

    async def _process_selection_only_query(self, query_request: QueryRequest) -> QueryResponse:
        """
        Process a query in selection-only mode

        Args:
            query_request: The query request

        Returns:
            QueryResponse with the answer from selected text
        """
        # Validate that selected text is sufficient for answering
        if not self._is_selected_text_sufficient(query_request.selected_text, query_request.query):
            # Generate a refusal response when selected text is insufficient
            return await self._generate_refusal_response(query_request)

        # Generate answer from selected text
        answer, sources = await self.llm_service.get_answer_from_selected_text(
            query=query_request.query,
            selected_text=query_request.selected_text
        )

        # Validate the response for selection-only mode
        is_valid, validation_msg = await self.llm_service.validate_response_for_hallucinations(
            response=answer,
            context=query_request.selected_text
        )

        if not is_valid:
            # If the response contains hallucinations, generate a refusal
            return await self._generate_refusal_response(query_request)

        # Calculate confidence score
        confidence = await self.llm_service.calculate_response_confidence(
            response=answer,
            context=query_request.selected_text,
            sources=sources
        )

        # Create response
        return QueryResponse(
            answer=answer,
            citation="Based on user-selected text",
            mode_used="selection-only",
            sources=sources,
            confidence=confidence
        )

    async def _generate_refusal_response(self, query_request: QueryRequest) -> QueryResponse:
        """
        Generate a refusal response when selected text is insufficient

        Args:
            query_request: The query request

        Returns:
            QueryResponse with refusal message
        """
        # Log the refusal case for analysis
        logger.info(f"Refusal case in selection-only mode: Query='{query_request.query}', "
                   f"Selected text length={len(query_request.selected_text) if query_request.selected_text else 0}")

        # Use the LLM to generate an appropriate refusal message
        prompt = f"""
        The user has selected the following text: "{query_request.selected_text}"
        The user's question is: "{query_request.query}"

        Generate a polite response explaining that the selected text is not sufficient to answer the question.
        Suggest that the user select more relevant text from the book that might contain the answer.
        Do not use any external knowledge.
        """

        # For now, we'll use a simple refusal message, but in practice you might want to use the LLM
        answer = f"I cannot answer this question based on the selected text. The selected text does not contain enough information to answer: '{query_request.query}'. Please select more relevant text from the book that might contain the answer."

        # Create response
        return QueryResponse(
            answer=answer,
            citation="N/A - Insufficient text provided",
            mode_used="selection-only",
            sources=[{
                "type": "refusal",
                "reason": "insufficient_selected_text",
                "selected_text_length": len(query_request.selected_text) if query_request.selected_text else 0
            }],
            confidence=0.0
        )

    async def _process_rag_query(self, query_request: QueryRequest) -> QueryResponse:
        """
        Process a query in RAG mode

        Args:
            query_request: The query request

        Returns:
            QueryResponse with the answer from RAG
        """
        if not query_request.book_id:
            raise ValueError("Book ID is required for RAG queries")

        # Retrieve relevant chunks from the vector database
        collection_name = f"book_{query_request.book_id}"
        retrieved_chunks = await self.retrieval_service.retrieve_relevant_chunks(
            collection_name=collection_name,
            query=query_request.query,
            limit=query_request.max_results or 5
        )

        # Check if we have sufficient context to answer the query
        if not retrieved_chunks:
            # No relevant chunks found, return a refusal response
            return await self._generate_refusal_response_for_rag(query_request)

        # Combine the context from retrieved chunks
        combined_context = " ".join([chunk.get("text", "") for chunk in retrieved_chunks])

        # Check if the context is sufficient to answer the query
        has_gap, gap_explanation = await self.llm_service.detect_information_gap(
            query=query_request.query,
            context=combined_context
        )

        if has_gap:
            # Context is insufficient, return a refusal response
            return await self._generate_refusal_response_for_rag(query_request)

        # Generate answer using the retrieved chunks
        answer, sources = await self.llm_service.get_answer_from_context(
            query=query_request.query,
            context_chunks=retrieved_chunks
        )

        # Validate the response to ensure it's based on the provided context
        is_valid, validation_msg = await self.llm_service.validate_response_for_hallucinations(
            response=answer,
            context=combined_context
        )

        if not is_valid:
            # If the response contains hallucinations, generate a refusal
            return await self._generate_refusal_response_for_rag(query_request)

        # Calculate confidence score
        confidence = await self.llm_service.calculate_response_confidence(
            response=answer,
            context=combined_context,
            sources=sources
        )

        # Create citation based on sources
        citation = f"Based on {len(sources)} book sections"

        return QueryResponse(
            answer=answer,
            citation=citation,
            mode_used="rag",
            sources=sources,
            confidence=confidence
        )

    async def _generate_refusal_response_for_rag(self, query_request: QueryRequest) -> QueryResponse:
        """
        Generate a refusal response when RAG context is insufficient

        Args:
            query_request: The query request

        Returns:
            QueryResponse with refusal message
        """
        # Log the refusal case for analysis
        logger.info(f"Refusal case in RAG mode: Query='{query_request.query}', "
                   f"Book ID={query_request.book_id}")

        from src.prompts.refusals import REFUSAL_NO_CONTEXT_TEMPLATE, REFUSAL_GENERAL_TEMPLATE
        import random

        # Select a random refusal template
        refusal_message = random.choice([REFUSAL_NO_CONTEXT_TEMPLATE, REFUSAL_GENERAL_TEMPLATE])

        # Format the message if it has placeholders
        try:
            answer = refusal_message.format(query=query_request.query)
        except KeyError:
            answer = refusal_message

        # Create response
        return QueryResponse(
            answer=answer,
            citation="N/A - Insufficient context",
            mode_used="rag",
            sources=[{
                "type": "refusal",
                "reason": "insufficient_context",
            }],
            confidence=0.0
        )

    def _is_selected_text_sufficient(self, selected_text: str, query: str) -> bool:
        """
        Determine if the selected text is sufficient to answer the query

        Args:
            selected_text: The text selected by the user
            query: The user's query

        Returns:
            True if the selected text likely contains enough information to answer the query
        """
        # Simple heuristic: check if selected text is long enough and contains relevant terms
        if len(selected_text.strip()) < 20:  # Too short to be useful
            return False

        # Additional checks could be implemented here
        # For example, keyword matching between query and selected text
        query_words = set(query.lower().split())
        selected_text_words = set(selected_text.lower().split())

        # If there's little overlap between query and selected text, it might not be sufficient
        common_words = query_words.intersection(selected_text_words)
        if len(common_words) == 0 and len(query_words) > 0:
            # No common words, but query isn't empty - might be insufficient
            return False

        return True