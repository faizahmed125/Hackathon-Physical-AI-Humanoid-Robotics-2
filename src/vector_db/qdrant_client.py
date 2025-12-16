from qdrant_client import QdrantClient
from qdrant_client.http import models
from typing import List, Dict, Optional
from src.config import settings
import uuid


class QdrantManager:
    COLLECTION_VECTOR_SIZE = 1536  # Default for OpenAI ada-002 embeddings

    def __init__(self):
        # Initialize Qdrant client based on configuration
        if settings.qdrant_https:
            self.client = QdrantClient(
                url=settings.qdrant_host,
                api_key=settings.qdrant_api_key,
                https=True
            )
        else:
            self.client = QdrantClient(
                host=settings.qdrant_host,
                port=settings.qdrant_port,
                api_key=settings.qdrant_api_key
            )

    def create_collection(self, collection_name: str, vector_size: int = 1536):
        """
        Create a new collection in Qdrant for storing embeddings

        Args:
            collection_name: Name of the collection to create
            vector_size: Size of the embedding vectors (default for OpenAI ada-002 is 1536)
        """
        # Check if collection already exists
        try:
            self.client.get_collection(collection_name)
            # Collection exists, no need to create
            return
        except:
            # Collection doesn't exist, create it
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE
                )
            )

    def store_embedding(self, collection_name: str, text_chunk: str, embedding: List[float],
                       metadata: Optional[Dict] = None) -> str:
        """
        Store a single embedding in the specified collection

        Args:
            collection_name: Name of the collection to store in
            text_chunk: Original text that was embedded
            embedding: Embedding vector
            metadata: Optional metadata to store with the embedding

        Returns:
            ID of the stored point
        """
        point_id = str(uuid.uuid4())

        self.client.upsert(
            collection_name=collection_name,
            points=[
                models.PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload={
                        "text": text_chunk,
                        "metadata": metadata or {}
                    }
                )
            ]
        )

        return point_id

    def store_embeddings(self, collection_name: str, texts: List[str], embeddings: List[List[float]],
                        metadata_list: Optional[List[Dict]] = None) -> List[str]:
        """
        Store multiple embeddings in the specified collection

        Args:
            collection_name: Name of the collection to store in
            texts: List of original texts that were embedded
            embeddings: List of embedding vectors
            metadata_list: Optional list of metadata to store with each embedding

        Returns:
            List of IDs of the stored points
        """
        point_ids = []
        points = []

        for i, (text, embedding) in enumerate(zip(texts, embeddings)):
            point_id = str(uuid.uuid4())
            point_ids.append(point_id)

            payload = {
                "text": text,
                "metadata": metadata_list[i] if metadata_list and i < len(metadata_list) else {}
            }

            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload=payload
                )
            )

        self.client.upsert(
            collection_name=collection_name,
            points=points
        )

        return point_ids

    def search_similar(self, collection_name: str, query_embedding: List[float],
                      limit: int = 5) -> List[Dict]:
        """
        Search for similar embeddings in the collection

        Args:
            collection_name: Name of the collection to search in
            query_embedding: Embedding vector to search for similar items
            limit: Maximum number of results to return

        Returns:
            List of dictionaries containing similar text chunks and their metadata
        """
        results = self.client.search(
            collection_name=collection_name,
            query_vector=query_embedding,
            limit=limit
        )

        return [
            {
                "id": result.id,
                "text": result.payload.get("text", ""),
                "metadata": result.payload.get("metadata", {}),
                "score": result.score
            }
            for result in results
        ]

    def delete_collection(self, collection_name: str):
        """
        Delete a collection and all its contents

        Args:
            collection_name: Name of the collection to delete
        """
        self.client.delete_collection(collection_name)

    def count_points(self, collection_name: str) -> int:
        """
        Count the number of points in a collection

        Args:
            collection_name: Name of the collection to count points in

        Returns:
            Number of points in the collection
        """
        collection_info = self.client.get_collection(collection_name)
        return collection_info.points_count