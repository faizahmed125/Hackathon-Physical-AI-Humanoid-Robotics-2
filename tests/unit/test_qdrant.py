import unittest
from unittest.mock import patch, MagicMock
from src.vector_db.qdrant_client import QdrantManager
import uuid


class TestQdrantManager(unittest.TestCase):

    def setUp(self):
        with patch('src.vector_db.qdrant_client.QdrantClient'):
            self.qdrant_manager = QdrantManager()

    @patch('src.vector_db.qdrant_client.QdrantClient')
    def test_create_collection(self, mock_client_class):
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        self.qdrant_manager.client = mock_client

        # Test collection creation
        collection_name = "test_collection"
        self.qdrant_manager.create_collection(collection_name)

        # Verify that create_collection was called on the client
        mock_client.create_collection.assert_called_once()

        # Check that the call was made with the correct parameters
        call_args = mock_client.create_collection.call_args
        self.assertEqual(call_args[1]['collection_name'], collection_name)

    @patch('src.vector_db.qdrant_client.QdrantClient')
    def test_store_embedding(self, mock_client_class):
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        self.qdrant_manager.client = mock_client

        # Test storing a single embedding
        collection_name = "test_collection"
        text_chunk = "Sample text chunk"
        embedding = [0.1, 0.2, 0.3]
        metadata = {"source": "test"}

        result_id = self.qdrant_manager.store_embedding(
            collection_name, text_chunk, embedding, metadata
        )

        # Verify that upsert was called
        mock_client.upsert.assert_called_once()

        # Check that the returned ID is a valid UUID string
        self.assertIsInstance(result_id, str)
        try:
            uuid.UUID(result_id)  # This will raise an error if not a valid UUID
        except ValueError:
            self.fail("store_embedding did not return a valid UUID string")

    @patch('src.vector_db.qdrant_client.QdrantClient')
    def test_store_embeddings(self, mock_client_class):
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        self.qdrant_manager.client = mock_client

        # Test storing multiple embeddings
        collection_name = "test_collection"
        texts = ["Text 1", "Text 2"]
        embeddings = [[0.1, 0.2], [0.3, 0.4]]
        metadata_list = [{"source": "test1"}, {"source": "test2"}]

        result_ids = self.qdrant_manager.store_embeddings(
            collection_name, texts, embeddings, metadata_list
        )

        # Verify that upsert was called
        mock_client.upsert.assert_called_once()

        # Check that the returned IDs are valid UUID strings
        self.assertEqual(len(result_ids), len(texts))
        for result_id in result_ids:
            self.assertIsInstance(result_id, str)
            try:
                uuid.UUID(result_id)
            except ValueError:
                self.fail("store_embeddings did not return valid UUID strings")

    @patch('src.vector_db.qdrant_client.QdrantClient')
    def test_search_similar(self, mock_client_class):
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        # Mock the search result
        mock_result = [
            MagicMock(id="test_id", payload={"text": "test", "metadata": {}}, score=0.9)
        ]
        mock_client.search.return_value = mock_result

        self.qdrant_manager.client = mock_client

        # Test searching for similar embeddings
        collection_name = "test_collection"
        query_embedding = [0.1, 0.2, 0.3]
        limit = 5

        results = self.qdrant_manager.search_similar(
            collection_name, query_embedding, limit
        )

        # Verify that search was called
        mock_client.search.assert_called_once()

        # Check the structure of the result
        self.assertEqual(len(results), 1)
        self.assertIn("id", results[0])
        self.assertIn("text", results[0])
        self.assertIn("metadata", results[0])
        self.assertIn("score", results[0])

    @patch('src.vector_db.qdrant_client.QdrantClient')
    def test_delete_collection(self, mock_client_class):
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        self.qdrant_manager.client = mock_client

        # Test deleting a collection
        collection_name = "test_collection"
        self.qdrant_manager.delete_collection(collection_name)

        # Verify that delete_collection was called
        mock_client.delete_collection.assert_called_once_with(collection_name)

    @patch('src.vector_db.qdrant_client.QdrantClient')
    def test_count_points(self, mock_client_class):
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        # Mock the collection info
        mock_collection_info = MagicMock()
        mock_collection_info.points_count = 42
        mock_client.get_collection.return_value = mock_collection_info

        self.qdrant_manager.client = mock_client

        # Test counting points
        collection_name = "test_collection"
        count = self.qdrant_manager.count_points(collection_name)

        # Verify that get_collection was called
        mock_client.get_collection.assert_called_once_with(collection_name)

        # Check the result
        self.assertEqual(count, 42)


if __name__ == "__main__":
    unittest.main()