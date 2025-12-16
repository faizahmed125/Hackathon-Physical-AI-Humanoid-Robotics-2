from typing import List, Tuple
import re


def clean_text(text: str) -> str:
    """
    Clean and preprocess text by removing extra whitespace, fixing common issues, etc.

    Args:
        text: Input text to clean

    Returns:
        Cleaned text
    """
    if not text:
        return ""

    # Remove extra whitespace and normalize spaces
    text = re.sub(r'\s+', ' ', text)

    # Remove special characters that might be problematic
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F-\x9F]', '', text)

    # Fix common OCR issues
    text = text.replace('ﬁ', 'fi').replace('ﬂ', 'fl')  # Ligatures
    text = text.replace('–', '-').replace('—', '-')    # Different types of dashes
    text = text.replace('“', '"').replace('”', '"')    # Smart quotes
    text = text.replace('‘', "'").replace('’', "'")    # Smart apostrophes

    # Remove extra spaces again after replacements
    text = re.sub(r'\s+', ' ', text).strip()

    return text


def chunk_text(text: str, chunk_size: int = 512, overlap: int = 50) -> List[dict]:
    """
    Split text into chunks of specified size with overlap

    Args:
        text: Input text to chunk
        chunk_size: Maximum size of each chunk (in characters)
        overlap: Number of overlapping characters between chunks

    Returns:
        List of dictionaries containing chunk information
    """
    if not text:
        return []

    # Clean the text first
    cleaned_text = clean_text(text)

    # Split text into sentences to avoid breaking sentences
    sentences = re.split(r'[.!?]+\s+', cleaned_text)
    chunks = []
    current_chunk = ""
    chunk_index = 0

    for sentence in sentences:
        # If adding this sentence would exceed chunk size
        if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
            # Save the current chunk
            chunks.append({
                "chunk_index": chunk_index,
                "content": current_chunk.strip(),
                "length": len(current_chunk)
            })

            # Start a new chunk with overlap from the previous chunk
            if overlap > 0:
                # Get the last 'overlap' characters from the current chunk to start the next
                overlap_text = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
                current_chunk = overlap_text + " " + sentence
            else:
                current_chunk = sentence
            chunk_index += 1
        else:
            current_chunk += " " + sentence if current_chunk else sentence

    # Add the final chunk if it has content
    if current_chunk.strip():
        chunks.append({
            "chunk_index": chunk_index,
            "content": current_chunk.strip(),
            "length": len(current_chunk)
        })

    return chunks


def chunk_text_by_tokens(text: str, max_tokens: int = 256) -> List[dict]:
    """
    Split text into chunks based on token count (approximation using words)

    Args:
        text: Input text to chunk
        max_tokens: Maximum number of tokens (words) per chunk

    Returns:
        List of dictionaries containing chunk information
    """
    if not text:
        return []

    words = text.split()
    chunks = []
    chunk_index = 0

    for i in range(0, len(words), max_tokens):
        chunk_words = words[i:i + max_tokens]
        chunk_text = " ".join(chunk_words)

        chunks.append({
            "chunk_index": chunk_index,
            "content": chunk_text,
            "word_count": len(chunk_words)
        })
        chunk_index += 1

    return chunks