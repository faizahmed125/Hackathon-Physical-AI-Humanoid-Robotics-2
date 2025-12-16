import openai
from typing import List, Union
import numpy as np
from src.config import settings


class EmbeddingGenerator:
    def __init__(self):
        openai.api_key = settings.openai_api_key

    def generate_embedding(self, text: str, model: str = "text-embedding-ada-002") -> List[float]:
        """
        Generate embedding for a single text

        Args:
            text: Input text to embed
            model: OpenAI embedding model to use

        Returns:
            Embedding vector as a list of floats
        """
        response = openai.Embedding.create(
            input=text,
            model=model
        )
        return response['data'][0]['embedding']

    def generate_embeddings(self, texts: List[str], model: str = "text-embedding-ada-002") -> List[List[float]]:
        """
        Generate embeddings for a list of texts

        Args:
            texts: List of input texts to embed
            model: OpenAI embedding model to use

        Returns:
            List of embedding vectors (each as a list of floats)
        """
        # OpenAI API allows up to 2048 texts in a single request
        batch_size = min(2048, len(texts))
        all_embeddings = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            response = openai.Embedding.create(
                input=batch,
                model=model
            )
            batch_embeddings = [item['embedding'] for item in response['data']]
            all_embeddings.extend(batch_embeddings)

        return all_embeddings

    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """
        Calculate cosine similarity between two embedding vectors

        Args:
            vec1: First embedding vector
            vec2: Second embedding vector

        Returns:
            Cosine similarity score between -1 and 1
        """
        # Convert to numpy arrays for calculation
        v1 = np.array(vec1)
        v2 = np.array(vec2)

        # Calculate cosine similarity
        dot_product = np.dot(v1, v2)
        norm_v1 = np.linalg.norm(v1)
        norm_v2 = np.linalg.norm(v2)

        if norm_v1 == 0 or norm_v2 == 0:
            return 0.0

        return dot_product / (norm_v1 * norm_v2)