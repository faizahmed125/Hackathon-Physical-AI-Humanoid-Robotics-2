import asyncio
from typing import List, Dict, Any, Optional
from uuid import UUID
import PyPDF2
from pathlib import Path
import logging

from src.ingestion.pdf_extractor import extract_text_from_pdf
from src.ingestion.chunker import chunk_text
from src.embeddings.embedding_generator import EmbeddingGenerator
from src.vector_db.qdrant_client import QdrantManager
from src.config import settings

logger = logging.getLogger(__name__)


class BookIngestionService:
    def __init__(self):
        self.embedding_generator = EmbeddingGenerator()
        self.qdrant_manager = QdrantManager()

    async def ingest_book(self, book_id: UUID, title: str, author: str, file_path: str,
                         progress_callback=None) -> int:
        """
        Ingest a book from a file path and index it in the vector database

        Args:
            book_id: Unique identifier for the book
            title: Title of the book
            author: Author of the book
            file_path: Path to the book file
            progress_callback: Optional callback function to report progress

        Returns:
            Number of text chunks indexed

        Raises:
            Exception: If ingestion fails at any step
        """
        total_steps = 5  # Total steps in the ingestion process
        current_step = 0

        try:
            # Step 1: Create collection for this book
            collection_name = f"book_{book_id}"
            self.qdrant_manager.create_collection(collection_name)
            current_step += 1
            if progress_callback:
                await progress_callback(current_step, total_steps, "Creating collection...")

            # Step 2: Extract text from PDF
            logger.info(f"Extracting text from book: {title}")
            text_pages = extract_text_from_pdf(file_path)
            if not text_pages:
                raise Exception(f"Failed to extract text from PDF: {file_path}")
            current_step += 1
            if progress_callback:
                await progress_callback(current_step, total_steps, "Extracting text...")

            # Combine all text for chunking
            full_text = ""
            page_info = {}
            for page_num, text in text_pages:
                full_text += f"\n[Page {page_num}]\n{text}"
                page_info[page_num] = text

            # Step 3: Chunk the text
            logger.info(f"Chunking text for book: {title}")
            chunks = chunk_text(full_text, chunk_size=1000, overlap=100)
            if not chunks:
                raise Exception(f"No text chunks generated from book: {title}")
            current_step += 1
            if progress_callback:
                await progress_callback(current_step, total_steps, "Chunking text...")

            # Prepare texts and metadata for embedding
            texts_to_embed = []
            metadata_list = []

            for chunk in chunks:
                texts_to_embed.append(chunk["content"])
                metadata_list.append({
                    "book_id": str(book_id),
                    "book_title": title,
                    "book_author": author,
                    "chunk_index": chunk["chunk_index"],
                    "length": chunk["length"]
                })

            # Step 4: Generate embeddings
            logger.info(f"Generating embeddings for book: {title} ({len(chunks)} chunks)")
            embeddings = self.embedding_generator.generate_embeddings(texts_to_embed)
            if not embeddings:
                raise Exception(f"Failed to generate embeddings for book: {title}")
            current_step += 1
            if progress_callback:
                await progress_callback(current_step, total_steps, f"Generating embeddings for {len(chunks)} chunks...")

            # Step 5: Store embeddings in Qdrant
            logger.info(f"Storing embeddings in Qdrant for book: {title}")
            self.qdrant_manager.store_embeddings(
                collection_name=collection_name,
                texts=texts_to_embed,
                embeddings=embeddings,
                metadata_list=metadata_list
            )
            current_step += 1
            if progress_callback:
                await progress_callback(current_step, total_steps, "Storing embeddings...")

            # Validate that content was properly indexed
            indexed_count = self.qdrant_manager.count_points(collection_name)
            if indexed_count != len(chunks):
                raise Exception(f"Mismatch in indexed content: expected {len(chunks)}, got {indexed_count}")

            logger.info(f"Completed ingestion for book: {title} ({len(chunks)} chunks indexed)")
            return len(chunks)

        except Exception as e:
            logger.error(f"Error during book ingestion for '{title}': {str(e)}")
            # Clean up by deleting the collection if it was created
            try:
                collection_name = f"book_{book_id}"
                self.qdrant_manager.delete_collection(collection_name)
            except:
                pass  # Ignore errors during cleanup
            raise e

    async def ingest_book_from_url(self, book_id: UUID, title: str, author: str, file_url_or_path: str) -> int:
        """
        Ingest a book from a URL or local file path

        Args:
            book_id: Unique identifier for the book
            title: Title of the book
            author: Author of the author
            file_url_or_path: URL or path to the book file

        Returns:
            Number of text chunks indexed
        """
        # For now, assume it's a local file path
        # In a real implementation, you'd download from URL first
        file_path = file_url_or_path
        return await self.ingest_book(book_id, title, author, file_path)

    def validate_file_format(self, file_path: str) -> bool:
        """
        Validate if the file format is supported

        Args:
            file_path: Path to the file to validate

        Returns:
            True if the file format is supported, False otherwise
        """
        file_extension = Path(file_path).suffix.lower()
        supported_formats = ['.pdf']

        if file_extension not in supported_formats:
            return False

        # Additional validation for PDF files
        if file_extension == '.pdf':
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    # If we can read the PDF, it's valid
                    return len(pdf_reader.pages) > 0
            except:
                return False

        return True

    async def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """
        Extract metadata from the book file

        Args:
            file_path: Path to the book file

        Returns:
            Dictionary containing extracted metadata
        """
        metadata = {}

        if file_path.lower().endswith('.pdf'):
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                pdf_metadata = pdf_reader.metadata

                if pdf_metadata:
                    metadata = {
                        'title': pdf_metadata.get('/Title', ''),
                        'author': pdf_metadata.get('/Author', ''),
                        'subject': pdf_metadata.get('/Subject', ''),
                        'creator': pdf_metadata.get('/Creator', ''),
                        'producer': pdf_metadata.get('/Producer', ''),
                        'creation_date': str(pdf_metadata.get('/CreationDate', '')),
                        'modification_date': str(pdf_metadata.get('/ModDate', ''))
                    }

        return metadata