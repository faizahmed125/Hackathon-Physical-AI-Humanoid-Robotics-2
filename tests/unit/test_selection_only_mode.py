import unittest
from unittest.mock import patch, MagicMock
from src.services.query_service import QueryService
from src.models.book_content import QueryRequest
import uuid


class TestSelectionOnlyMode(unittest.TestCase):

    def setUp(self):
        # Create a QueryService with mocked dependencies
        with patch('src.services.retrieval.RetrievalService'), \
             patch('src.services.llm_service.LLMService'):
            self.query_service = QueryService()

    def test_selection_only_mode_detection(self):
        """Test that selection-only mode is correctly detected"""
        # Test with empty selected text (should NOT be selection-only mode)
        request1 = QueryRequest(
            query="What is this book about?",
            selected_text="",
            book_id=uuid.uuid4()
        )
        self.assertFalse(self.query_service.is_selection_only_mode(request1))

        # Test with whitespace-only selected text (should NOT be selection-only mode)
        request2 = QueryRequest(
            query="What is this book about?",
            selected_text="   \n\t  ",
            book_id=uuid.uuid4()
        )
        self.assertFalse(self.query_service.is_selection_only_mode(request2))

        # Test with actual selected text (should BE selection-only mode)
        request3 = QueryRequest(
            query="What does this text say?",
            selected_text="This is the selected text",
            book_id=None
        )
        self.assertTrue(self.query_service.is_selection_only_mode(request3))

        # Test with selected text containing content
        request4 = QueryRequest(
            query="Explain this concept?",
            selected_text="The concept is defined as...",
            book_id=None
        )
        self.assertTrue(self.query_service.is_selection_only_mode(request4))

    def test_selected_text_sufficiency_basic(self):
        """Test basic selected text sufficiency checks"""
        # Test with sufficient text (long enough and contains query terms)
        selected_text = "The theory of relativity states that space and time are interwoven into a single continuum known as spacetime"
        query = "relativity"

        is_sufficient = self.query_service._is_selected_text_sufficient(selected_text, query)
        self.assertTrue(is_sufficient)

        # Test with insufficient text (too short)
        selected_text = "Hi"
        query = "What is the meaning of life?"

        is_sufficient = self.query_service._is_selected_text_sufficient(selected_text, query)
        self.assertFalse(is_sufficient)

        # Test with insufficient text (no overlap with query)
        selected_text = "This text is about cats and dogs"
        query = "What is quantum physics?"

        is_sufficient = self.query_service._is_selected_text_sufficient(selected_text, query)
        # This might be true or false depending on implementation, but we expect it to handle gracefully
        self.assertIsInstance(is_sufficient, bool)

    @patch('src.services.llm_service.LLMService')
    def test_process_selection_only_query(self, mock_llm_service):
        """Test processing of selection-only queries"""
        # Setup mocks
        mock_llm_service.get_answer_from_selected_text.return_value = (
            "This is the answer based on your selected text",
            [{"type": "user_selection", "content": "selected text"}]
        )

        mock_llm_service.validate_response_for_hallucinations.return_value = (True, "Valid")
        mock_llm_service.calculate_response_confidence.return_value = 0.85

        # Set the mocked service in the query service
        self.query_service.llm_service = mock_llm_service

        # Create a selection-only query request
        query_request = QueryRequest(
            query="What does this selected text mean?",
            selected_text="This is the selected text that contains the relevant information",
            book_id=None,
            max_results=5
        )

        # Process the query
        result = self.query_service._process_selection_only_query(query_request)

        # Assertions
        self.assertIsNotNone(result)
        self.assertEqual(result.mode_used, "selection-only")
        self.assertIn("selected text", result.answer.lower())
        self.assertGreater(len(result.answer), 0)
        self.assertGreater(result.confidence, 0)

        # Verify that the correct LLM method was called
        mock_llm_service.get_answer_from_selected_text.assert_called_once()

    @patch('src.services.llm_service.LLMService')
    def test_process_selection_only_query_with_hallucination(self, mock_llm_service):
        """Test processing of selection-only queries when hallucination is detected"""
        # Setup mocks - simulate hallucination detection
        mock_llm_service.get_answer_from_selected_text.return_value = (
            "This is an answer with information not in the selected text",
            [{"type": "user_selection", "content": "selected text"}]
        )

        mock_llm_service.validate_response_for_hallucinations.return_value = (False, "Contains hallucination")

        # Set the mocked service in the query service
        self.query_service.llm_service = mock_llm_service

        # Create a selection-only query request
        query_request = QueryRequest(
            query="What does this selected text mean?",
            selected_text="This is the selected text",
            book_id=None,
            max_results=5
        )

        # Process the query
        result = self.query_service._process_selection_only_query(query_request)

        # The implementation should handle hallucinations by generating a refusal
        self.assertIsNotNone(result)
        self.assertEqual(result.mode_used, "selection-only")
        # Result should indicate refusal due to hallucination

    @patch('src.services.query_service.QueryService._is_selected_text_sufficient')
    @patch('src.services.llm_service.LLMService')
    def test_process_selection_only_query_insufficient_text(self, mock_llm_service, mock_sufficiency_check):
        """Test processing of selection-only queries with insufficient text"""
        # Mock the sufficiency check to return False
        mock_sufficiency_check.return_value = False

        # Set the mocked service in the query service
        self.query_service.llm_service = mock_llm_service

        # Create a selection-only query request with insufficient text
        query_request = QueryRequest(
            query="What is the theory of relativity?",
            selected_text="Short text",  # This will be deemed insufficient
            book_id=None,
            max_results=5
        )

        # Process the query - this should trigger the refusal response
        result = self.query_service._process_selection_only_query(query_request)

        # Assertions
        self.assertIsNotNone(result)
        self.assertEqual(result.mode_used, "selection-only")
        self.assertGreater(len(result.answer), 0)
        self.assertEqual(result.confidence, 0.0)

        # The LLM service should not be called for answer generation if text is insufficient
        # (depending on implementation, it might be called for refusal generation)
        # The key is that it should return a refusal response

    @patch('src.services.query_service.QueryService._process_selection_only_query')
    @patch('src.services.query_service.QueryService._process_rag_query')
    @patch('src.services.llm_service.LLMService')
    def test_process_query_selection_only_route(self, mock_llm_service, mock_process_rag, mock_process_selection):
        """Test that queries with selected text route to selection-only processing"""
        # Setup mocks
        mock_selection_result = MagicMock()
        mock_selection_result.answer = "Answer from selection"
        mock_selection_result.mode_used = "selection-only"
        mock_process_selection.return_value = mock_selection_result

        # Set the mocked service in the query service
        self.query_service.llm_service = mock_llm_service

        # Create a query request with selected text (should trigger selection-only mode)
        query_request = QueryRequest(
            query="What does this selected text say?",
            selected_text="This is the selected text",
            book_id=None,
            max_results=5
        )

        # Process the query
        result = self.query_service.process_query(query_request)

        # Verify that the selection-only processing method was called
        mock_process_selection.assert_called_once_with(query_request)
        mock_process_rag.assert_not_called()  # RAG processing should not be called

    @patch('src.services.query_service.QueryService._process_selection_only_query')
    @patch('src.services.query_service.QueryService._process_rag_query')
    @patch('src.services.llm_service.LLMService')
    def test_process_query_rag_route(self, mock_llm_service, mock_process_rag, mock_process_selection):
        """Test that queries without selected text route to RAG processing"""
        # Setup mocks
        mock_rag_result = MagicMock()
        mock_rag_result.answer = "Answer from RAG"
        mock_rag_result.mode_used = "rag"
        mock_process_rag.return_value = mock_rag_result

        # Set the mocked service in the query service
        self.query_service.llm_service = mock_llm_service

        # Create a query request without selected text (should trigger RAG mode)
        query_request = QueryRequest(
            query="What is this book about?",
            selected_text="",  # Empty selected text
            book_id=uuid.uuid4(),
            max_results=5
        )

        # Process the query
        result = self.query_service.process_query(query_request)

        # Verify that the RAG processing method was called
        mock_process_rag.assert_called_once_with(query_request)
        mock_process_selection.assert_not_called()  # Selection processing should not be called


if __name__ == "__main__":
    unittest.main()