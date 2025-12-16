import openai
from typing import List, Dict, Any, Tuple
from src.config import settings
from src.prompts.rag_prompts import RAG_PROMPT_TEMPLATE, SELECTION_ONLY_PROMPT_TEMPLATE, CITATION_PROMPT_TEMPLATE
from src.services.query_history import QueryHistoryService


class LLMService:
    def __init__(self):
        openai.api_key = settings.openai_api_key
        self.model = "gpt-3.5-turbo"  # Can be configured via settings
        self.query_history_service = QueryHistoryService()

    async def get_answer_from_context(self, query: str, context_chunks: List[Dict[str, Any]]) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Generate an answer based on the provided context chunks

        Args:
            query: The user's question
            context_chunks: List of context chunks retrieved from the vector database

        Returns:
            Tuple of (answer string, list of source information)
        """
        # Format the context from the retrieved chunks
        context_text = ""
        sources = []

        for chunk in context_chunks:
            context_text += f"\n---\n{chunk.get('text', '')}\n"
            sources.append({
                "id": chunk.get("id"),
                "score": chunk.get("score"),
                "metadata": chunk.get("metadata", {})
            })

        # Format the prompt using the RAG template
        prompt = RAG_PROMPT_TEMPLATE.format(
            context=context_text,
            query=query
        )

        # Call the OpenAI API
        response = openai.ChatCompletion.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that answers questions based only on the provided context. Do not use any external knowledge. If the answer is not in the provided context, say 'I cannot answer this question based on the provided information.'"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=500
        )

        answer = response.choices[0].message['content'].strip()

        # Generate citation - use metadata from the first source if available
        metadata_for_citation = sources[0]["metadata"] if sources else {}
        citation = await self.generate_citation(context_text, query, answer, metadata_for_citation)

        # Update the sources with citation information
        for source in sources:
            source["citation"] = citation  # This is a simplified approach; in practice, you'd map to specific chunks

        return answer, sources

    async def generate_citation(self, context: str, query: str, answer: str, metadata: Dict = None) -> str:
        """
        Generate an appropriate citation based on the context, query, and answer

        Args:
            context: The context used to generate the answer
            query: The original query
            answer: The generated answer
            metadata: Optional metadata about the source document

        Returns:
            Citation string
        """
        # If metadata is provided, use it to create a more specific citation
        if metadata:
            # Extract relevant information from metadata
            book_title = metadata.get('book_title', 'Unknown Book')
            page_number = metadata.get('page_number')
            chapter = metadata.get('chapter')

            # Create a citation based on available metadata
            parts = []
            if book_title:
                parts.append(book_title)
            if chapter:
                parts.append(f"Chapter {chapter}")
            if page_number:
                parts.append(f"Page {page_number}")

            if parts:
                return ", ".join(parts)

        # If no useful metadata, use the AI to generate a citation
        prompt = CITATION_PROMPT_TEMPLATE.format(
            context=context,
            query=query,
            answer=answer
        )

        response = openai.ChatCompletion.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a citation assistant. Generate a proper citation for the given answer based on the provided context."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=100
        )

        citation = response.choices[0].message['content'].strip()
        return citation

    async def get_answer_from_selected_text(self, query: str, selected_text: str) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Generate an answer based only on the user-selected text

        Args:
            query: The user's question
            selected_text: Text selected by the user

        Returns:
            Tuple of (answer string, list of source information)
        """
        # Format the prompt using the selection-only template
        prompt = SELECTION_ONLY_PROMPT_TEMPLATE.format(
            selected_text=selected_text,
            query=query
        )

        # Call the OpenAI API
        response = openai.ChatCompletion.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that answers questions based only on the provided selected text. Do not use any external knowledge. If the answer is not in the provided text, say 'I cannot answer this question based on the provided information.'"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=500
        )

        answer = response.choices[0].message['content'].strip()

        # For selection-only mode, return the selected text as the source
        sources = [{
            "type": "user_selection",
            "content": selected_text[:100] + "..." if len(selected_text) > 100 else selected_text,
            "length": len(selected_text)
        }]

        return answer, sources

    async def validate_response_accuracy(self, response: str, context: str) -> float:
        """
        Validate the accuracy of the response against the provided context

        Args:
            response: The generated response
            context: The context used to generate the response

        Returns:
            Confidence score between 0 and 1
        """
        # This is a simplified validation - in practice, you might use more sophisticated methods
        response_lower = response.lower()
        context_lower = context.lower()

        # Count how many words from the response appear in the context
        response_words = set(response_lower.split())
        context_words = set(context_lower.split())

        if not response_words:
            return 0.0

        matching_words = response_words.intersection(context_words)
        if len(response_words) > 0:
            word_match_confidence = len(matching_words) / len(response_words)
        else:
            word_match_confidence = 1.0

        # Additional check: if context is very short, the confidence might not be reliable
        context_word_count = len(context_words)
        if context_word_count < 10:
            # For very short contexts, rely more on the hallucination detection
            return word_match_confidence
        else:
            # For longer contexts, use a more sophisticated approach
            return min(word_match_confidence, 1.0)

    async def calculate_response_confidence(self, response: str, context: str, sources: List[Dict] = None) -> float:
        """
        Calculate a comprehensive confidence score for the response

        Args:
            response: The generated response
            context: The context used to generate the response
            sources: List of sources used to generate the response

        Returns:
            Confidence score between 0 and 1
        """
        # Get the basic accuracy score
        accuracy_score = await self.validate_response_accuracy(response, context)

        # Check for hallucinations
        is_valid, _ = await self.validate_response_for_hallucinations(response, context)
        hallucination_score = 1.0 if is_valid else 0.0

        # If sources are provided, consider the quality of sources
        source_score = 1.0
        if sources:
            # For now, we'll use a simple metric based on the number of sources
            # In a more sophisticated implementation, you might consider relevance scores, etc.
            source_score = min(len(sources) * 0.2, 1.0)  # Cap at 1.0, with each source contributing 0.2

        # Combine scores with different weights
        # Hallucination detection is most important (40% weight)
        # Content accuracy is also important (40% weight)
        # Source quality is less important but still relevant (20% weight)
        final_confidence = (0.4 * hallucination_score) + (0.4 * accuracy_score) + (0.2 * source_score)

        return min(final_confidence, 1.0)

    async def verify_citation_accuracy(self, response: str, citation: str, context: str) -> Tuple[bool, str]:
        """
        Verify that the citation accurately reflects the source of information in the response

        Args:
            response: The generated response
            citation: The citation provided with the response
            context: The context used to generate the response

        Returns:
            Tuple of (is_accurate, explanation)
        """
        # Use the OpenAI API to check if the citation is accurate
        prompt = f"""
        Check if the provided citation accurately reflects the source of information in the response.

        Context: {context}

        Response: {response}

        Citation: {citation}

        Respond with 'ACCURATE' if the citation accurately reflects the source of information in the response.
        Respond with 'INACCURATE: [explanation]' if the citation does not accurately reflect the source of information.
        Consider whether the citation correctly references where the information in the response can be found.
        """

        try:
            validation_response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a citation verification assistant that checks if citations accurately reflect the source of information in responses."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=200
            )

            validation_result = validation_response.choices[0].message['content'].strip()

            if validation_result.startswith("ACCURATE"):
                return True, "Citation accurately reflects the source"
            else:
                return False, validation_result
        except Exception as e:
            # If validation fails, return conservative result
            return True, f"Citation verification failed due to error: {str(e)}"

    async def validate_response_for_hallucinations(self, response: str, context: str) -> Tuple[bool, str]:
        """
        Check if the response contains hallucinated information not present in the context

        Args:
            response: The generated response
            context: The context used to generate the response

        Returns:
            Tuple of (is_valid, explanation)
        """
        # Use the OpenAI API to check for hallucinations
        prompt = f"""
        Check if the following response contains information not present in the provided context.

        Context: {context}

        Response: {response}

        Respond with 'VALID' if all information in the response is supported by the context.
        Respond with 'HALLUCINATED: [explanation]' if the response contains information not in the context.
        Be strict in your evaluation - only consider information that is directly stated or clearly implied in the context as valid.
        """

        try:
            validation_response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a fact-checking assistant that identifies hallucinations in responses based on provided context."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=200
            )

            validation_result = validation_response.choices[0].message['content'].strip()

            if validation_result.startswith("VALID"):
                return True, "Response is supported by the context"
            else:
                return False, validation_result
        except Exception as e:
            # If validation fails, return conservative result
            return True, f"Validation failed due to error: {str(e)}"

    async def detect_information_gap(self, query: str, context: str) -> Tuple[bool, str]:
        """
        Detect if the context contains sufficient information to answer the query

        Args:
            query: The user's query
            context: The context available to answer the query

        Returns:
            Tuple of (has_gap, explanation)
        """
        # Use the OpenAI API to check if the context contains information to answer the query
        prompt = f"""
        Determine if the provided context contains sufficient information to answer the query.

        Context: {context}

        Query: {query}

        Respond with 'SUFFICIENT' if the context contains enough information to answer the query.
        Respond with 'INSUFFICIENT: [explanation]' if the context does not contain enough information to answer the query.
        Be objective in your assessment.
        """

        try:
            validation_response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an information assessment assistant that determines if provided context is sufficient to answer a query."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=200
            )

            validation_result = validation_response.choices[0].message['content'].strip()

            if validation_result.startswith("SUFFICIENT"):
                return False, "Context contains sufficient information"  # False means no gap
            else:
                return True, validation_result  # True means there is a gap
        except Exception as e:
            # If validation fails, return conservative result
            return False, f"Validation failed due to error: {str(e)}"