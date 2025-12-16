import PyPDF2
from typing import List, Tuple
import io


def extract_text_from_pdf(pdf_path: str) -> List[Tuple[int, str]]:
    """
    Extract text from PDF file with page numbers

    Args:
        pdf_path: Path to the PDF file

    Returns:
        List of tuples containing (page_number, text_content)
    """
    text_pages = []

    with open(pdf_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)

        for page_num, page in enumerate(pdf_reader.pages):
            text = page.extract_text()
            text_pages.append((page_num + 1, text))

    return text_pages


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> List[Tuple[int, str]]:
    """
    Extract text from PDF bytes with page numbers

    Args:
        pdf_bytes: PDF content as bytes

    Returns:
        List of tuples containing (page_number, text_content)
    """
    text_pages = []

    pdf_file = io.BytesIO(pdf_bytes)
    pdf_reader = PyPDF2.PdfReader(pdf_file)

    for page_num, page in enumerate(pdf_reader.pages):
        text = page.extract_text()
        text_pages.append((page_num + 1, text))

    return text_pages