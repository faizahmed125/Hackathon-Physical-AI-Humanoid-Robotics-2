import unittest
from unittest.mock import patch, MagicMock
from src.services.query_service import QueryService
from src.models.book_content import QueryRequest
import uuid


class TestRAGFunctionality(unittest.TestCase):

    def setUp(self):
        # Create a QueryService with mocked dependencies
        with patch('src.services.retrieval.RetrievalService'), \
             patch('src.services.llm_service.LLMService'):
            self.query_service = QueryService()

    @patch('src.services.retrieval.RetrievalService')
    @patch('src.services.llm_service.LLMService')
    def test_full_rag_query_process(self, mock_llm_service, mock_retrieval_service):
        """Test the complete RAG query process"""
        # Setup mocks
        mock_retrieval_service.retrieve_relevant_chunks.return_value = [
            {"text": "Sample context text", "score": 0.9, "id": "chunk1", "metadata": {}}
        ]

        mock_llm_service.get_answer_from_context.return_value = (
            "This is the answer based on context",
            [{"id": "chunk1", "metadata": {}}]
        )

        mock_llm_service.calculate_response_confidence.return_value = 0.85
        mock_llm_service.validate_response_for_hallucinations.return_value = (True, "Valid")

        # Set the mocked services in the query service
        self.query_service.retrieval_service = mock_retrieval_service
        self.query_service.llm_service = mock_llm_service

        # Create a query request
        query_request = QueryRequest(
            query="What is this book about?",
            selected_text="",
            book_id=uuid.uuid4(),
            max_results=5
        )

        # Execute the query
        result = self.query_service.process_query(query_request)

        # Assertions
        self.assertIsNotNone(result)
        self.assertEqual(result.mode_used, "rag")
        self.assertGreater(len(result.answer), 0)
        self.assertGreater(result.confidence, 0)

        # Verify that the appropriate methods were called
        mock_retrieval_service.retrieve_relevant_chunks.assert_called_once()
        mock_llm_service.get_answer_from_context.assert_called_once()

    @patch('src.services.llm_service.LLMService')
    def test_selection_only_mode_process(self, mock_llm_service):
        """Test the selection-only mode process"""
        # Setup mocks
        mock_llm_service.get_answer_from_selected_text.return_value = (
            "This is the answer based on selected text",
            [{"type": "user_selection", "content": "selected text"}]
        )

        mock_llm_service.calculate_response_confidence.return_value = 0.9
        mock_llm_service.validate_response_for_hallucinations.return_value = (True, "Valid")

        # Set the mocked service in the query service
        self.query_service.llm_service = mock_llm_service

        # Create a query request with selected text
        query_request = QueryRequest(
            query="What does this selected text say?",
            selected_text="This is the selected text that contains the answer",
            book_id=None,
            max_results=5
        )

        # Execute the query
        result = self.query_service.process_query(query_request)

        # Assertions
        self.assertIsNotNone(result)
        self.assertEqual(result.mode_used, "selection-only")
        self.assertIn("selected text", result.answer.lower())
        self.assertGreater(result.confidence, 0)

        # Verify that the appropriate methods were called
        mock_llm_service.get_answer_from_selected_text.assert_called_once()

    @patch('src.services.retrieval.RetrievalService')
    @patch('src.services.llm_service.LLMService')
    def test_rag_query_with_insufficient_context(self, mock_llm_service, mock_retrieval_service):
        """Test RAG query when there's insufficient context"""
        # Setup mocks - return empty chunks to simulate insufficient context
        mock_retrieval_service.retrieve_relevant_chunks.return_value = []

        # Set the mocked services in the query service
        self.query_service.retrieval_service = mock_retrieval_service
        self.query_service.llm_service = mock_llm_service

        # Create a query request
        query_request = QueryRequest(
            query="What is the meaning of life according to this book?",
            selected_text="",
            book_id=uuid.uuid4(),
            max_results=5
        )

        # Execute the query
        result = self.query_service.process_query(query_request)

        # Assertions
        self.assertIsNotNone(result)
        self.assertEqual(result.mode_used, "rag")
        # Result should indicate refusal or lack of information
        self.assertGreater(len(result.answer), 0)

    @patch('src.services.query_service.QueryService._is_selected_text_sufficient')
    @patch('src.services.llm_service.LLMService')
    def test_selection_only_with_insufficient_text(self, mock_llm_service, mock_sufficiency_check):
        """Test selection-only mode when the selected text is insufficient"""
        # Mock the sufficiency check to return False
        mock_sufficiency_check.return_value = False

        # Set the mocked service in the query service
        self.query_service.llm_service = mock_llm_service

        # Create a query request with insufficient selected text
        query_request = QueryRequest(
            query="What is the theory of relativity?",
            selected_text="Short text",
            book_id=None,
            max_results=5
        )

        # Execute the query
        result = self.query_service.process_query(query_request)

        # Assertions
        self.assertIsNotNone(result)
        self.assertEqual(result.mode_used, "selection-only")
        # Result should indicate refusal due to insufficient text
        self.assertGreater(len(result.answer), 0)
        self.assertEqual(result.confidence, 0.0)

    def test_query_mode_detection(self):
        """Test that the service correctly detects which mode to use"""
        # Test RAG mode (no selected text)
        rag_request = QueryRequest(
            query="What is this book about?",
            selected_text="",
            book_id=uuid.uuid4()
        )
        self.assertFalse(self.query_service.is_selection_only_mode(rag_request))

        # Test selection-only mode (with selected text)
        selection_request = QueryRequest(
            query="What does this text say?",
            selected_text="This is selected text",
            book_id=None
        )
        self.assertTrue(self.query_service.is_selection_only_mode(selection_request))

        # Test selection-only mode (with selected text that's just whitespace)
        whitespace_request = QueryRequest(
            query="What does this text say?",
            selected_text="   ",
            book_id=None
        )
        self.assertFalse(self.query_service.is_selection_only_mode(whitespace_request))


if __name__ == "__main__":
    unittest.main()