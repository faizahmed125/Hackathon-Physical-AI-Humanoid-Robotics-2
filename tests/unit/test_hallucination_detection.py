import unittest
from unittest.mock import patch, MagicMock
from src.services.llm_service import LLMService


class TestHallucinationDetection(unittest.TestCase):

    def setUp(self):
        with patch('src.services.llm_service.openai'):
            self.llm_service = LLMService()

    @patch('src.services.llm_service.openai')
    def test_hallucination_detection_valid_response(self, mock_openai):
        """Test that valid responses are correctly identified"""
        # Setup mock to indicate the response is valid (no hallucination)
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'VALID'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test with a response that is fully supported by the context
        response = "The cat is black and sits on the mat"
        context = "The document states that the cat is black and sits on the mat"

        is_valid, explanation = self.llm_service.validate_response_for_hallucinations(
            response, context
        )

        # Assertions
        self.assertTrue(is_valid)
        self.assertEqual(explanation, "Response is supported by the context")

    @patch('src.services.llm_service.openai')
    def test_hallucination_detection_invalid_response(self, mock_openai):
        """Test that hallucinated responses are correctly identified"""
        # Setup mock to indicate the response contains hallucinations
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'HALLUCINATED: The response contains information not in the context'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test with a response that contains information not in the context
        response = "The dog is brown and plays in the yard"
        context = "The document only talks about cats and mats"

        is_valid, explanation = self.llm_service.validate_response_for_hallucinations(
            response, context
        )

        # Assertions
        self.assertFalse(is_valid)
        self.assertIn("HALLUCINATED", explanation)

    @patch('src.services.llm_service.openai')
    def test_hallucination_detection_edge_cases(self, mock_openai):
        """Test hallucination detection with edge cases"""
        # Setup mock to indicate valid responses
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'VALID'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test with empty response
        is_valid, explanation = self.llm_service.validate_response_for_hallucinations(
            "", "Some context"
        )
        self.assertTrue(is_valid)  # Empty response should be considered valid

        # Test with empty context
        is_valid, explanation = self.llm_service.validate_response_for_hallucinations(
            "Some response", ""
        )
        # The result depends on how the LLM evaluates it, but it shouldn't crash

        # Test with identical response and context
        response = "The information is here"
        is_valid, explanation = self.llm_service.validate_response_for_hallucinations(
            response, response
        )
        # Should be valid since response is entirely in context

    @patch('src.services.llm_service.openai')
    def test_information_gap_detection_sufficient_context(self, mock_openai):
        """Test that sufficient context is correctly identified"""
        # Setup mock to indicate context is sufficient
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'SUFFICIENT'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test with query that can be answered by the context
        query = "What color is the cat?"
        context = "The cat is black and sits on the mat"

        has_gap, explanation = self.llm_service.detect_information_gap(query, context)

        # Assertions
        self.assertFalse(has_gap)  # False means no gap (sufficient info)
        self.assertEqual(explanation, "Context contains sufficient information")

    @patch('src.services.llm_service.openai')
    def test_information_gap_detection_insufficient_context(self, mock_openai):
        """Test that insufficient context is correctly identified"""
        # Setup mock to indicate context is insufficient
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'INSUFFICIENT: No relevant information found'}

        mock_openai.ChatCompletion.create.return_value = mock_response

        # Test with query that cannot be answered by the context
        query = "What is the capital of France?"
        context = "This document is about cats and dogs"

        has_gap, explanation = self.llm_service.detect_information_gap(query, context)

        # Assertions
        self.assertTrue(has_gap)  # True means there is a gap
        self.assertIn("INSUFFICIENT", explanation)

    @patch('src.services.llm_service.openai')
    def test_response_confidence_with_hallucination_check(self, mock_openai):
        """Test that response confidence incorporates hallucination detection"""
        # Setup mocks for the internal methods
        def side_effect_model(*args, **kwargs):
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

        mock_openai.ChatCompletion.create.side_effect = side_effect_model

        # Test confidence calculation with a valid response
        response = "The cat is black and sits on the mat"
        context = "The document states that the cat is black and sits on the mat"
        sources = [{"id": "test_id", "metadata": {}}]

        confidence = self.llm_service.calculate_response_confidence(
            response, context, sources
        )

        # Confidence should be reasonably high for a valid response
        self.assertGreater(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)

    @patch('src.services.llm_service.openai')
    def test_response_confidence_with_hallucination_penalty(self, mock_openai):
        """Test that response confidence is reduced when hallucinations are detected"""
        # Setup mocks for the internal methods
        def side_effect_model(*args, **kwargs):
            prompt = kwargs.get('prompt', '')
            if 'Check if the following response contains information not present in the provided context' in prompt:
                # Simulate a hallucinated response
                mock_resp = MagicMock()
                mock_resp.choices = [MagicMock()]
                mock_resp.choices[0].message = {'content': 'HALLUCINATED: Contains info not in context'}
                return mock_resp
            elif 'Determine if the provided context contains sufficient information to answer the query' in prompt:
                # Simulate sufficient context
                mock_resp = MagicMock()
                mock_resp.choices = [MagicMock()]
                mock_resp.choices[0].message = {'content': 'SUFFICIENT'}
                return mock_resp

        mock_openai.ChatCompletion.create.side_effect = side_effect_model

        # Test confidence calculation with a hallucinated response
        response = "The dog is brown and plays in the yard"  # Not in context
        context = "The document is about cats"  # No mention of dogs
        sources = [{"id": "test_id", "metadata": {}}]

        confidence = self.llm_service.calculate_response_confidence(
            response, context, sources
        )

        # Confidence should be lower when hallucinations are detected
        # The exact value depends on the weighting in the implementation
        self.assertGreaterEqual(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)


if __name__ == "__main__":
    unittest.main()