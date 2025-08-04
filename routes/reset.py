import os
from fastapi import APIRouter
from databases.models import SessionLocal, FileMetadata
from vector_store import reset_faiss

router = APIRouter()

UPLOAD_DIR = "storage"  # kamu pakai "storage" bukan "uploads"
EMBEDDING_DIR = "embeddings"
METADATA_PICKLE_PATH = os.path.join(EMBEDDING_DIR, "metadata.pkl")

@router.delete("/reset")
def reset_all():
    # Hapus semua file dari storage/
    for filename in os.listdir(UPLOAD_DIR):
        file_path = os.path.join(UPLOAD_DIR, filename)
        if os.path.isfile(file_path):
            os.remove(file_path)

    # Hapus metadata dari SQLite
    db = SessionLocal()
    db.query(FileMetadata).delete()
    db.commit()
    db.close()

    # Reset FAISS index
    reset_faiss()

    # (Opsional) Hapus metadata.pkl jika masih dipakai
    if os.path.exists(METADATA_PICKLE_PATH):
        os.remove(METADATA_PICKLE_PATH)

    return {"message": "Semua file, metadata, dan index berhasil dihapus."}
