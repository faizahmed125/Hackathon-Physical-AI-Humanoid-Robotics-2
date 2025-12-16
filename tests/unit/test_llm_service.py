import unittest
from unittest.mock import patch, MagicMock
from src.services.llm_service import LLMService


class TestLLMService(unittest.TestCase):

    def setUp(self):
        with patch('src.services.llm_service.openai'):
            self.llm_service = LLMService()

    @patch('src.services.llm_service.openai')
    def test_get_answer_from_context(self, mock_openai):
        # Setup mock response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'This is a test answer'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test the method
        context_chunks = [
            {
                "text": "This is sample context text",
                "metadata": {"page": 1, "chapter": "Introduction"}
            }
        ]
        result_answer, result_sources = self.llm_service.get_answer_from_context(
            query="What is the topic?",
            context_chunks=context_chunks
        )

        # Assertions
        self.assertEqual(result_answer, 'This is a test answer')
        self.assertIsInstance(result_sources, list)

        # Verify the API was called
        mock_openai.ChatCompletion.create.assert_called_once()

    @patch('src.services.llm_service.openai')
    def test_get_answer_from_selected_text(self, mock_openai):
        # Setup mock response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'This is a test answer from selected text'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test the method
        result_answer, result_sources = self.llm_service.get_answer_from_selected_text(
            query="What does this text say?",
            selected_text="This is the selected text"
        )

        # Assertions
        self.assertEqual(result_answer, 'This is a test answer from selected text')
        self.assertIsInstance(result_sources, list)

        # Verify the API was called
        mock_openai.ChatCompletion.create.assert_called_once()

    def test_validate_response_accuracy(self):
        # Test with response that has high overlap with context
        response = "The cat sat on the mat"
        context = "The cat sat on the mat and was very comfortable"

        accuracy = self.llm_service.validate_response_accuracy(response, context)

        # Should have high accuracy since most words in response appear in context
        self.assertGreater(accuracy, 0.5)

        # Test with response that has no overlap with context
        response = "Dog running in the park"
        context = "Cat sleeping on the mat"

        accuracy = self.llm_service.validate_response_accuracy(response, context)

        # Should have low accuracy since words don't overlap much
        self.assertLess(accuracy, 0.5)

        # Test with empty response
        response = ""
        context = "Some context text"

        accuracy = self.llm_service.validate_response_accuracy(response, context)

        # Should return 0.0 for empty response
        self.assertEqual(accuracy, 0.0)

    @patch('src.services.llm_service.openai')
    def test_validate_response_for_hallucinations_valid(self, mock_openai):
        # Setup mock response that indicates the response is valid
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'VALID'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test the method
        is_valid, explanation = self.llm_service.validate_response_for_hallucinations(
            response="This information is in the context",
            context="This information is in the context"
        )

        # Assertions
        self.assertTrue(is_valid)
        self.assertEqual(explanation, "Response is supported by the context")

    @patch('src.services.llm_service.openai')
    def test_validate_response_for_hallucinations_invalid(self, mock_openai):
        # Setup mock response that indicates hallucination
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'HALLUCINATED: Some explanation here'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test the method
        is_valid, explanation = self.llm_service.validate_response_for_hallucinations(
            response="This information is not in the context",
            context="Completely different context"
        )

        # Assertions
        self.assertFalse(is_valid)
        self.assertIn("HALLUCINATED", explanation)

    @patch('src.services.llm_service.openai')
    def test_detect_information_gap_sufficient(self, mock_openai):
        # Setup mock response that indicates context is sufficient
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'SUFFICIENT'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test the method
        has_gap, explanation = self.llm_service.detect_information_gap(
            query="What is the topic?",
            context="The topic is about cats and dogs"
        )

        # Assertions
        self.assertFalse(has_gap)  # False means no gap (sufficient)
        self.assertEqual(explanation, "Context contains sufficient information")

    @patch('src.services.llm_service.openai')
    def test_detect_information_gap_insufficient(self, mock_openai):
        # Setup mock response that indicates context is insufficient
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'INSUFFICIENT: No relevant information found'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test the method
        has_gap, explanation = self.llm_service.detect_information_gap(
            query="What is the capital of France?",
            context="This text is about cats"
        )

        # Assertions
        self.assertTrue(has_gap)  # True means there is a gap
        self.assertIn("INSUFFICIENT", explanation)

    @patch('src.services.llm_service.openai')
    def test_calculate_response_confidence(self, mock_openai):
        # Setup mock responses for the internal methods
        def side_effect(*args, **kwargs):
            prompt = kwargs.get('prompt', '')
            if 'Check if the following response contains information not present in the provided context' in prompt:
                # Simulate a valid response (no hallucination)
                mock_resp = MagicMock()
                mock_resp.choices = [MagicMock()]
                mock_resp.choices[0].message = {'content': 'VALID'}
                return mock_resp
            elif 'Determine if the provided context contains sufficient information to answer the query' in prompt:
                # Simulate sufficient context
                mock_resp = MagicMock()
                mock_resp.choices = [MagicMock()]
                mock_resp.choices[0].message = {'content': 'SUFFICIENT'}
                return mock_resp

        mock_openai.ChatCompletion.create.side_effect = side_effect

        # Test the method
        sources = [{"id": "test_id", "metadata": {}}]
        confidence = self.llm_service.calculate_response_confidence(
            response="This information is in the context",
            context="This information is in the context",
            sources=sources
        )

        # Assertions
        self.assertGreater(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)

    @patch('src.services.llm_service.openai')
    def test_verify_citation_accuracy(self, mock_openai):
        # Setup mock response that indicates citation is accurate
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'ACCURATE'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test the method
        is_accurate, explanation = self.llm_service.verify_citation_accuracy(
            response="The information is on page 5",
            citation="Page 5",
            context="The information is on page 5 of the document"
        )

        # Assertions
        self.assertTrue(is_accurate)
        self.assertIn("accurately", explanation.lower())


if __name__ == "__main__":
    unittest.main()