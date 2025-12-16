import unittest
from unittest.mock import patch, mock_open
from src.ingestion.pdf_extractor import extract_text_from_pdf, extract_text_from_pdf_bytes
from src.ingestion.chunker import chunk_text, clean_text


class TestPDFExtractor(unittest.TestCase):

    @patch("builtins.open", new_callable=mock_open, read_data=b"fake pdf content")
    @patch("src.ingestion.pdf_extractor.PyPDF2.PdfReader")
    def test_extract_text_from_pdf(self, mock_pdf_reader, mock_file):
        # Setup mock
        mock_page = type('Page', (), {'extract_text': lambda: "Sample text from page 1"})()
        mock_pdf_reader.return_value.pages = [mock_page]

        # Call function
        result = extract_text_from_pdf("fake_path.pdf")

        # Assertions
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0][1], "Sample text from page 1")

    @patch("src.ingestion.pdf_extractor.PyPDF2.PdfReader")
    def test_extract_text_from_pdf_bytes(self, mock_pdf_reader):
        # Setup mock
        mock_page = type('Page', (), {'extract_text': lambda: "Sample text from page"})()
        mock_pdf_reader.return_value.pages = [mock_page]

        # Call function
        result = extract_text_from_pdf_bytes(b"fake pdf bytes")

        # Assertions
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0][1], "Sample text from page")


class TestChunker(unittest.TestCase):

    def test_clean_text(self):
        # Test basic cleaning
        dirty_text = "This  is   a\ttest\n\nwith  extra  spaces."
        cleaned = clean_text(dirty_text)
        self.assertEqual(cleaned, "This is a test with extra spaces.")

        # Test special character removal
        text_with_special = "Text\x00with\x08special\x0Bchars"
        cleaned = clean_text(text_with_special)
        # Special characters should be removed
        self.assertNotIn("\x00", cleaned)
        self.assertNotIn("\x08", cleaned)
        self.assertNotIn("\x0B", cleaned)

        # Test ligature replacement
        text_with_ligatures = "This is a ffi ligature test"
        cleaned = clean_text(text_with_ligatures)
        # This test might need adjustment based on actual ligature handling in the function

    def test_chunk_text(self):
        # Test basic chunking
        text = "This is a test. This is only a test. Please do not panic."
        chunks = chunk_text(text, chunk_size=20, overlap=5)

        # Should have multiple chunks
        self.assertGreater(len(chunks), 1)

        # Check that chunks are not empty
        for chunk in chunks:
            self.assertGreater(len(chunk["content"]), 0)
            self.assertIn("content", chunk)
            self.assertIn("chunk_index", chunk)
            self.assertIn("length", chunk)

    def test_chunk_text_empty(self):
        # Test chunking empty text
        chunks = chunk_text("", chunk_size=20, overlap=5)
        self.assertEqual(chunks, [])

    def test_chunk_text_single_chunk(self):
        # Test text that fits in a single chunk
        text = "Short text"
        chunks = chunk_text(text, chunk_size=50, overlap=5)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]["content"], text)


if __name__ == "__main__":
    unittest.main()