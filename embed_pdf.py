import fitz  # PyMuPDF
from typing import List
from utils import get_embedding  # atau sesuaikan path
import re

def clean_text(text: str) -> str:
    # Bersihkan spasi, newline, dsb
    return re.sub(r'\s+', ' ', text).strip()

def split_text_into_chunks(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    words = text.split()
    chunks = []

    i = 0
    while i < len(words):
        chunk = words[i:i + chunk_size]
        chunks.append(" ".join(chunk))
        i += chunk_size - overlap

    return chunks

def extract_text_from_pdf(file_path: str) -> str:
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return clean_text(text)

def embed_pdf(file_path: str) -> List[dict]:
    full_text = extract_text_from_pdf(file_path)
    chunks = split_text_into_chunks(full_text)

    embedded_chunks = []
    for chunk in chunks:
        embedding = get_embedding(chunk)
        embedded_chunks.append({
            "embedding": embedding,
            "text": chunk
        })

    return embedded_chunks
