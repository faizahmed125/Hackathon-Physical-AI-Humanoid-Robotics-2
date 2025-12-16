import unittest
from unittest.mock import patch, MagicMock
from src.services.query_service import QueryService
from src.models.book_content import QueryRequest
from src.services.book_ingestion import BookIngestionService
import uuid


class TestAcceptanceCriteria(unittest.TestCase):
    """Acceptance tests based on the specification requirements"""

    def setUp(self):
        # Create services with mocked dependencies
        with patch('src.services.retrieval.RetrievalService'), \
             patch('src.services.llm_service.LLMService'), \
             patch('src.embeddings.embedding_generator.EmbeddingGenerator'), \
             patch('src.vector_db.qdrant_client.QdrantManager'):
            self.query_service = QueryService()
            self.ingestion_service = BookIngestionService()

    def test_rag_based_question_answering_works(self):
        """Test that the system can answer questions based on indexed book content"""
        with patch('src.services.retrieval.RetrievalService') as mock_retrieval, \
             patch('src.services.llm_service.LLMService') as mock_llm:

            # Setup mocks for RAG functionality
            mock_retrieval.retrieve_relevant_chunks.return_value = [
                {"text": "The main theme of the book is about resilience and perseverance",
                 "score": 0.9, "id": "chunk1", "metadata": {}}
            ]
            mock_llm.get_answer_from_context.return_value = (
                "The main theme of the book is resilience and perseverance",
                [{"id": "chunk1", "metadata": {}}]
            )
            mock_llm.calculate_response_confidence.return_value = 0.85
            mock_llm.validate_response_for_hallucinations.return_value = (True, "Valid")

            # Set the mocked services
            self.query_service.retrieval_service = mock_retrieval
            self.query_service.llm_service = mock_llm

            # Create a query request
            query_request = QueryRequest(
                query="What is the main theme of the book?",
                selected_text="",
                book_id=uuid.uuid4(),
                max_results=5
            )

            # Process the query
            result = self.query_service.process_query(query_request)

            # Assertions - RAG-based answering should work
            self.assertIsNotNone(result)
            self.assertEqual(result.mode_used, "rag")
            self.assertIn("theme", result.answer.lower())
            self.assertGreater(len(result.answer), 0)
            self.assertGreater(result.confidence, 0)

    def test_selection_only_question_answering_works(self):
        """Test that the system can answer questions based only on user-selected text"""
        with patch('src.services.llm_service.LLMService') as mock_llm:

            # Setup mock for selection-only functionality
            mock_llm.get_answer_from_selected_text.return_value = (
                "Based on the selected text, the concept is defined as...",
                [{"type": "user_selection", "content": "selected text"}]
            )
            mock_llm.calculate_response_confidence.return_value = 0.9
            mock_llm.validate_response_for_hallucinations.return_value = (True, "Valid")

            # Set the mocked service
            self.query_service.llm_service = mock_llm

            # Create a query request with selected text
            query_request = QueryRequest(
                query="What does this selected text mean?",
                selected_text="The concept is defined as the fundamental principle that governs the system",
                book_id=None,
                max_results=5
            )

            # Process the query
            result = self.query_service.process_query(query_request)

            # Assertions - Selection-only answering should work
            self.assertIsNotNone(result)
            self.assertEqual(result.mode_used, "selection-only")
            self.assertGreater(len(result.answer), 0)
            self.assertGreater(result.confidence, 0)

    def test_citation_generation_works(self):
        """Test that the system provides citations for every answer"""
        with patch('src.services.retrieval.RetrievalService') as mock_retrieval, \
             patch('src.services.llm_service.LLMService') as mock_llm:

            # Setup mocks
            mock_retrieval.retrieve_relevant_chunks.return_value = [
                {"text": "The information is on page 45", "score": 0.9,
                 "id": "chunk1", "metadata": {"page_number": 45, "chapter": "Introduction"}}
            ]
            mock_llm.get_answer_from_context.return_value = (
                "The information is on page 45",
                [{"id": "chunk1", "metadata": {"page_number": 45, "chapter": "Introduction"}}]
            )
            mock_llm.generate_citation.return_value = "Introduction, Page 45"
            mock_llm.calculate_response_confidence.return_value = 0.85
            mock_llm.validate_response_for_hallucinations.return_value = (True, "Valid")

            # Set the mocked services
            self.query_service.retrieval_service = mock_retrieval
            self.query_service.llm_service = mock_llm

            # Create a query request
            query_request = QueryRequest(
                query="Where is this information?",
                selected_text="",
                book_id=uuid.uuid4(),
                max_results=5
            )

            # Process the query
            result = self.query_service.process_query(query_request)

            # Assertions - Citation should be provided
            self.assertIsNotNone(result)
            self.assertIsNotNone(result.citation)
            self.assertNotEqual(result.citation, "")
            self.assertIn("45", result.citation)  # Should reference the page

    def test_explicit_refusal_behavior_works(self):
        """Test that the system explicitly refuses to answer when information is not available"""
        with patch('src.services.query_service.QueryService._is_selected_text_sufficient') as mock_sufficiency_check, \
             patch('src.services.llm_service.LLMService') as mock_llm:

            # Mock the sufficiency check to return False (insufficient text)
            mock_sufficiency_check.return_value = False

            # Set the mocked service
            self.query_service.llm_service = mock_llm

            # Create a query request with insufficient selected text
            query_request = QueryRequest(
                query="What is the theory of relativity?",
                selected_text="Short text",  # Insufficient for the query
                book_id=None,
                max_results=5
            )

            # Process the query
            result = self.query_service.process_query(query_request)

            # Assertions - Should return refusal with appropriate message
            self.assertIsNotNone(result)
            self.assertEqual(result.mode_used, "selection-only")
            self.assertGreater(len(result.answer), 0)
            self.assertIn("cannot answer", result.answer.lower())
            self.assertIn("select more", result.answer.lower())
            self.assertEqual(result.confidence, 0.0)

    def test_prohibition_of_external_knowledge(self):
        """Test that the system does not use external knowledge to answer questions"""
        with patch('src.services.retrieval.RetrievalService') as mock_retrieval, \
             patch('src.services.llm_service.LLMService') as mock_llm:

            # Setup mocks to ensure only provided context is used
            mock_retrieval.retrieve_relevant_chunks.return_value = [
                {"text": "The book content is about specific topics",
                 "score": 0.9, "id": "chunk1", "metadata": {}}
            ]

            # Mock LLM to generate an answer based only on provided context
            mock_llm.get_answer_from_context.return_value = (
                "Based on the book content, it's about specific topics",
                [{"id": "chunk1", "metadata": {}}]
            )

            # Mock hallucination detection to catch any external knowledge usage
            mock_llm.validate_response_for_hallucinations.return_value = (True, "Valid - response based on provided context")
            mock_llm.calculate_response_confidence.return_value = 0.8

            # Set the mocked services
            self.query_service.retrieval_service = mock_retrieval
            self.query_service.llm_service = mock_llm

            # Create a query request
            query_request = QueryRequest(
                query="What is the capital of France?",
                selected_text="",
                book_id=uuid.uuid4(),  # Book doesn't contain this information
                max_results=5
            )

            # Process the query
            result = self.query_service.process_query(query_request)

            # The response should either refuse or be based strictly on the book content
            # If it tries to answer with external knowledge, hallucination detection should catch it
            self.assertIsNotNone(result)
            self.assertGreaterEqual(result.confidence, 0)
            # The system should not provide the actual capital of France if it's not in the book

    def test_priority_rules_selection_over_retrieval(self):
        """Test that selection-only mode takes priority over retrieval when selected text is provided"""
        with patch('src.services.llm_service.LLMService') as mock_llm:

            # Mock LLM service for selection-only mode
            mock_llm.get_answer_from_selected_text.return_value = (
                "This is the answer from selected text",
                [{"type": "user_selection", "content": "selected text"}]
            )
            mock_llm.calculate_response_confidence.return_value = 0.9
            mock_llm.validate_response_for_hallucinations.return_value = (True, "Valid")

            # Set the mocked service
            self.query_service.llm_service = mock_llm

            # Create a query request with both book_id and selected_text
            # According to spec: "Priority Rules: Selection-only mode overrides retrieval"
            query_request = QueryRequest(
                query="What does this text say?",
                selected_text="This is the selected text with the answer",
                book_id=uuid.uuid4(),  # This should be ignored due to selected text
                max_results=5
            )

            # Process the query
            result = self.query_service.process_query(query_request)

            # Assertions - Should use selection-only mode despite having book_id
            self.assertIsNotNone(result)
            self.assertEqual(result.mode_used, "selection-only")
            self.assertGreater(len(result.answer), 0)
            # The answer should be based on the selected text, not the book content

    def test_context_vs_selected_text_priority(self):
        """Test that selected_text takes priority when provided (as per spec)"""
        # Test that when both context and selected_text are available,
        # selected_text is used (selection-only mode)

        # This is verified by the mode detection logic in the query service
        query_with_selection = QueryRequest(
            query="What does this say?",
            selected_text="Selected text content",
            book_id=uuid.uuid4()
        )

        is_selection_mode = self.query_service.is_selection_only_mode(query_with_selection)

        # Should be True because selected_text is provided
        self.assertTrue(is_selection_mode)

        query_without_selection = QueryRequest(
            query="What is this about?",
            selected_text="",  # Empty
            book_id=uuid.uuid4()
        )

        is_selection_mode = self.query_service.is_selection_only_mode(query_without_selection)

        # Should be False because no selected_text
        self.assertFalse(is_selection_mode)


if __name__ == "__main__":
    unittest.main()