from fastapi import APIRouter, UploadFile, File, Form
import os
from file_handler import extract_text_from_file
from embedding import get_embedding
from vector_store import add_vector
import hashlib
from databases.models import FileMetadata, SessionLocal, FileCategory
from load_vector_store import load_vector_store
from vector_store import reset_faiss  # pastikan di-import
from typing import List



router = APIRouter()
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def get_file_hash(file_bytes):
    return hashlib.sha256(file_bytes).hexdigest()

metadata_store = {}  # sementara di memori

@router.post("/upload")
async def upload_file(file: UploadFile = File(...), categories: List[int] = Form(...)):
    file_bytes = await file.read()
    file_hash = get_file_hash(file_bytes)

    db = SessionLocal()
    existing = db.query(FileMetadata).filter_by(file_hash=file_hash).first()
    if existing:
        db.close()
        return {"message": "File sudah pernah diupload"}

    # Simpan file ke disk
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(file_bytes)

    # Ekstrak text & simpan metadata
    extracted_text = extracted_text = extract_text_from_file(file_path)

    preview_text = extracted_text[:500]

    # Deteksi filetype
    filetype = detect_filetype(file.filename)

    for index in categories:
        db.add(FileCategory(file_hash=file_hash, category_id=index))

    file_record = FileMetadata(
        file_hash=file_hash,
        filename=file.filename,
        filepath=file_path,
        preview=preview_text,
        filetype=filetype,
    )
    db.add(file_record)
    db.commit()
    db.close()

    # 🔄 Rebuild FAISS index dari DB setelah upload
    reset_faiss()

    return {
        "status": "uploaded and reindexed",
        "filename": file.filename,
        "text_preview": preview_text,
        "categories": categories,
    }


def detect_filetype(filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    if ext in [".pdf"]:
        return "pdf"
    elif ext in [".xls", ".xlsx", ".csv"]:
        return "excel"
    elif ext in [".doc", ".docx", ".odt", ".rtf"]:
        return "word"
    elif ext in [".ppt", ".pptx", ".odp"]:
        return "presentation"
    elif ext in [".txt", ".md", ".log"]:
        return "text"
    elif ext in [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".tiff"]:
        return "image"
    elif ext in [".mp4", ".mov", ".avi", ".mkv", ".webm"]:
        return "video"
    elif ext in [".mp3", ".wav", ".ogg", ".flac", ".aac"]:
        return "audio"
    elif ext in [".zip", ".rar", ".7z", ".tar", ".gz"]:
        return "archive"
    elif ext in [".py", ".js", ".html", ".css", ".json", ".xml", ".sh"]:
        return "code"
    else:
        return "other"