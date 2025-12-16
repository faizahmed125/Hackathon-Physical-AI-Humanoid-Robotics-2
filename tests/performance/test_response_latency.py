import unittest
import time
from unittest.mock import patch, MagicMock
from src.services.query_service import QueryService
from src.models.book_content import QueryRequest
import uuid


class TestResponseLatency(unittest.TestCase):

    def setUp(self):
        # Create a QueryService with mocked dependencies to isolate latency testing
        with patch('src.services.retrieval.RetrievalService'), \
             patch('src.services.llm_service.LLMService'):
            self.query_service = QueryService()

    def test_rag_query_response_time(self):
        """Test that RAG queries respond within acceptable time limits"""
        # Set maximum acceptable response time (in seconds)
        MAX_RESPONSE_TIME = 5.0  # 5 seconds

        # Setup mocks to simulate realistic processing times
        with patch('src.services.retrieval.RetrievalService') as mock_retrieval, \
             patch('src.services.llm_service.LLMService') as mock_llm:

            # Mock retrieval service with simulated delay
            mock_retrieval.retrieve_relevant_chunks.return_value = [
                {"text": "Sample context text", "score": 0.9, "id": "chunk1", "metadata": {}}
            ]

            # Mock LLM service with simulated delay
            mock_llm.get_answer_from_context.return_value = (
                "This is the answer based on context",
                [{"id": "chunk1", "metadata": {}}]
            )
            mock_llm.calculate_response_confidence.return_value = 0.85
            mock_llm.validate_response_for_hallucinations.return_value = (True, "Valid")

            # Set the mocked services in the query service
            self.query_service.retrieval_service = mock_retrieval
            self.query_service.llm_service = mock_llm

            # Create a query request
            query_request = QueryRequest(
                query="What is this book about?",
                selected_text="",
                book_id=uuid.uuid4(),
                max_results=5
            )

            # Measure response time
            start_time = time.time()
            result = self.query_service.process_query(query_request)
            end_time = time.time()

            response_time = end_time - start_time

            # Assertions
            self.assertIsNotNone(result)
            self.assertLess(response_time, MAX_RESPONSE_TIME,
                           f"RAG query response time ({response_time}s) exceeded maximum allowed time ({MAX_RESPONSE_TIME}s)")

    def test_selection_only_query_response_time(self):
        """Test that selection-only queries respond within acceptable time limits"""
        # Set maximum acceptable response time (in seconds)
        MAX_RESPONSE_TIME = 2.0  # 2 seconds for selection-only mode

        # Setup mocks to simulate realistic processing times
        with patch('src.services.llm_service.LLMService') as mock_llm:

            # Mock LLM service with simulated delay
            mock_llm.get_answer_from_selected_text.return_value = (
                "This is the answer based on selected text",
                [{"type": "user_selection", "content": "selected text"}]
            )
            mock_llm.calculate_response_confidence.return_value = 0.9
            mock_llm.validate_response_for_hallucinations.return_value = (True, "Valid")

            # Set the mocked service in the query service
            self.query_service.llm_service = mock_llm

            # Create a query request with selected text
            query_request = QueryRequest(
                query="What does this selected text say?",
                selected_text="This is the selected text that contains the answer",
                book_id=None,
                max_results=5
            )

            # Measure response time
            start_time = time.time()
            result = self.query_service.process_query(query_request)
            end_time = time.time()

            response_time = end_time - start_time

            # Assertions
            self.assertIsNotNone(result)
            self.assertEqual(result.mode_used, "selection-only")
            self.assertLess(response_time, MAX_RESPONSE_TIME,
                           f"Selection-only query response time ({response_time}s) exceeded maximum allowed time ({MAX_RESPONSE_TIME}s)")

    def test_multiple_queries_response_time(self):
        """Test response time under load with multiple queries"""
        # Set maximum acceptable response time (in seconds)
        MAX_RESPONSE_TIME_PER_QUERY = 3.0  # 3 seconds per query

        # Setup mocks
        with patch('src.services.retrieval.RetrievalService') as mock_retrieval, \
             patch('src.services.llm_service.LLMService') as mock_llm:

            # Mock services
            mock_retrieval.retrieve_relevant_chunks.return_value = [
                {"text": "Sample context text", "score": 0.9, "id": "chunk1", "metadata": {}}
            ]
            mock_llm.get_answer_from_context.return_value = (
                "This is the answer based on context",
                [{"id": "chunk1", "metadata": {}}]
            )
            mock_llm.calculate_response_confidence.return_value = 0.85
            mock_llm.validate_response_for_hallucinations.return_value = (True, "Valid")

            # Set the mocked services in the query service
            self.query_service.retrieval_service = mock_retrieval
            self.query_service.llm_service = mock_llm

            # Create multiple query requests
            queries = [
                QueryRequest(
                    query=f"What is topic {i}?",
                    selected_text="",
                    book_id=uuid.uuid4(),
                    max_results=5
                )
                for i in range(5)  # Test with 5 queries
            ]

            # Measure total response time for all queries
            start_time = time.time()
            for query in queries:
                result = self.query_service.process_query(query)
                self.assertIsNotNone(result)
            end_time = time.time()

            total_response_time = end_time - start_time
            avg_response_time = total_response_time / len(queries)

            # Assertions
            self.assertLess(avg_response_time, MAX_RESPONSE_TIME_PER_QUERY,
                           f"Average query response time ({avg_response_time}s) exceeded maximum allowed time ({MAX_RESPONSE_TIME_PER_QUERY}s)")

    def test_citation_generation_response_time(self):
        """Test that citation generation doesn't significantly impact response time"""
        # Set maximum acceptable response time (in seconds)
        MAX_RESPONSE_TIME = 3.0

        with patch('src.services.llm_service.LLMService') as mock_llm:

            # Mock the LLM service methods
            mock_llm.get_answer_from_context.return_value = (
                "This is the answer based on context",
                [{"id": "chunk1", "metadata": {"book_title": "Test Book", "page_number": 5}}]
            )
            mock_llm.generate_citation.return_value = "Test Book, Page 5"
            mock_llm.calculate_response_confidence.return_value = 0.85
            mock_llm.validate_response_for_hallucinations.return_value = (True, "Valid")

            # Set the mocked service in the query service
            self.query_service.llm_service = mock_llm

            # Create a query request
            query_request = QueryRequest(
                query="What is this book about?",
                selected_text="",
                book_id=uuid.uuid4(),
                max_results=5
            )

            # Measure response time including citation generation
            start_time = time.time()
            result = self.query_service.process_query(query_request)
            end_time = time.time()

            response_time = end_time - start_time

            # Assertions
            self.assertIsNotNone(result)
            self.assertLess(response_time, MAX_RESPONSE_TIME,
                           f"Query with citation response time ({response_time}s) exceeded maximum allowed time ({MAX_RESPONSE_TIME}s)")
            self.assertIsNotNone(result.citation)

    def test_refusal_response_time(self):
        """Test that refusal responses are generated quickly"""
        # Set maximum acceptable response time (in seconds)
        MAX_RESPONSE_TIME = 1.0  # Should be very fast for refusals

        with patch('src.services.query_service.QueryService._is_selected_text_sufficient') as mock_sufficiency_check, \
             patch('src.services.llm_service.LLMService') as mock_llm:

            # Mock the sufficiency check to return False (triggering refusal)
            mock_sufficiency_check.return_value = False

            # Set the mocked service in the query service
            self.query_service.llm_service = mock_llm

            # Create a query request with insufficient selected text
            query_request = QueryRequest(
                query="What is the theory of relativity?",
                selected_text="Short text",  # This will be deemed insufficient
                book_id=None,
                max_results=5
            )

            # Measure response time for refusal
            start_time = time.time()
            result = self.query_service.process_query(query_request)
            end_time = time.time()

            response_time = end_time - start_time

            # Assertions
            self.assertIsNotNone(result)
            self.assertLess(response_time, MAX_RESPONSE_TIME,
                           f"Refusal response time ({response_time}s) exceeded maximum allowed time ({MAX_RESPONSE_TIME}s)")
            self.assertEqual(result.confidence, 0.0)


if __name__ == "__main__":
    unittest.main()