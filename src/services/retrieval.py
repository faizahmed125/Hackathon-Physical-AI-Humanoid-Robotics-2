from typing import List, Dict, Any
from src.embeddings.embedding_generator import EmbeddingGenerator
from src.vector_db.qdrant_client import QdrantManager
from src.config import settings


class RetrievalService:
    def __init__(self):
        self.embedding_generator = EmbeddingGenerator()
        self.qdrant_manager = QdrantManager()

    async def retrieve_relevant_chunks(self, collection_name: str, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant text chunks from the vector database based on the query

        Args:
            collection_name: Name of the Qdrant collection to search in
            query: Query string to find relevant chunks
            limit: Maximum number of results to return

        Returns:
            List of dictionaries containing relevant text chunks and metadata
        """
        # Generate embedding for the query
        query_embedding = self.embedding_generator.generate_embedding(query)

        # Search for similar embeddings in the collection
        results = self.qdrant_manager.search_similar(
            collection_name=collection_name,
            query_embedding=query_embedding,
            limit=limit
        )

        return results

    async def retrieve_all_chunks_for_book(self, book_id: str) -> List[Dict[str, Any]]:
        """
        Retrieve all chunks for a specific book (useful for comprehensive analysis)

        Args:
            book_id: ID of the book to retrieve chunks for

        Returns:
            List of all text chunks for the book
        """
        collection_name = f"book_{book_id}"
        # Note: This would require a method in QdrantManager to retrieve all points
        # For now, we'll return an empty list as this is not a typical use case
        # A full scan of all vectors is expensive and generally not recommended
        raise NotImplementedError("Full retrieval not implemented due to performance concerns")