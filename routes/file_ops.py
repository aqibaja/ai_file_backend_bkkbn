from fastapi import APIRouter, UploadFile, File, Query
import os
import hashlib

from file_handler import extract_text_from_file
from embedding import get_embedding
from vector_store import (
    add_vector,
    search_vector_store,
    delete_from_vector_store,
    reset_faiss,
    get_db_faiss_mismatch,
    save_vector_store,
    add_to_index_from_file
)
from databases.models import FileMetadata, SessionLocal, Category, FileCategory
from pydantic import BaseModel
from sqlalchemy import func



router = APIRouter()
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def get_file_hash(file_bytes):
    return hashlib.sha256(file_bytes).hexdigest()

# ==========================
# 🔍 Search
# ==========================
@router.get("/search")
def search(q: str, page: int = 1, size: int = 10):
    results = search_vector_store(q, top_k=100, page=page, size=size)
    return results

# ==========================
# 🧪 Debug Mismatch
# ==========================
@router.get("/debug/mismatch")
def mismatch_check():
    return get_db_faiss_mismatch()

# ==========================
# 🔄 Resync FAISS from DB
# ==========================
@router.post("/resync")
def resync():
    result = reset_faiss()
    return result

# ==========================
# 📂 List Files
# ==========================
@router.get("/files")
def list_files(
    filetype: str = Query(None, description="Filter by filetype: pdf, excel, word, video, etc."),
    page: int = 1,
    size: int = 10000
):
    db: Session = SessionLocal()
    query = db.query(FileMetadata)

    if filetype:
        query = query.filter(FileMetadata.filetype == filetype.lower())

    total = query.count()
    results = query.offset((page - 1) * size).limit(size).all()
    db.close()

    return {
        "page": page,
        "size": size,
        "total_results": total,
        "results": [{
            "file_hash": f.file_hash,
            "filename": f.filename,
            "filepath": f.filepath,
            "preview": f.preview,
            "filetype": f.filetype
        } for f in results]
    }

# ==========================
# ❌ Delete File
# ==========================
@router.delete("/delete/{file_hash}")
def delete_file(file_hash: str):
    db = SessionLocal()
    file = db.query(FileMetadata).filter_by(file_hash=file_hash).first()
    if not file:
        db.close()
        return {"error": "File tidak ditemukan"}

    # Hapus file dari disk
    try:
        os.remove(file.filepath)
    except FileNotFoundError:
        pass

    # Hapus dari vector store dan database
    delete_from_vector_store(file_hash)
    db.delete(file)
    db.commit()
    db.close()

    return {"status": "deleted", "file_hash": file_hash}

# ========================== 
# 📄 Categories
# ==========================

class CategoryCreate(BaseModel):
    name: str
    description: str = ""

@router.post("/categories")
def create_category(data: CategoryCreate):
    db = SessionLocal()
    existing = db.query(Category).filter_by(name=data.name).first()
    if existing:
        db.close()
        return {"message": "Category already exists"}

    category = Category(name=data.name, description=data.description)
    db.add(category)
    db.commit()
    db.close()
    return {"message": "Category created"}

# ========================== 
# 📄 Assign Categories
# ==========================

class AssignCategory(BaseModel):
    file_hash: str
    category_id: int

@router.post("/assign-category")
def assign_category(data: AssignCategory):
    db = SessionLocal()
    existing = db.query(FileCategory).filter_by(file_hash=data.file_hash, category_id=data.category_id).first()
    if not existing:
        db.add(FileCategory(file_hash=data.file_hash, category_id=data.category_id))
        db.commit()
    db.close()
    return {"message": "Category assigned"}

# ========================== 
# 📄 Get Files by Category
# ==========================

@router.get("/files/by-category")
def get_files_by_category(category_id: int):
    db = SessionLocal()
    file_ids = db.query(FileCategory.file_hash).filter_by(category_id=category_id).all()
    file_ids = [f[0] for f in file_ids]
    files = db.query(FileMetadata).filter(FileMetadata.file_hash.in_(file_ids)).all()
    db.close()
    return [{
        "file_hash": f.file_hash,
        "filename": f.filename,
        "filepath": f.filepath,
        "filetype": f.filetype
    } for f in files]

# ========================== 
# 📄 Category Summary
# ==========================

@router.get("/categories/summary")
def get_category_summary():
    db: Session = SessionLocal()

    results = (
        db.query(
            Category.id,
            Category.name,
            func.count(FileCategory.file_hash).label("file_count")
        )
        .outerjoin(FileCategory, FileCategory.category_id == Category.id)
        .group_by(Category.id)
        .order_by(func.count(FileCategory.file_hash).desc())
        .all()
    )

    db.close()

    return [
        {"id": cat_id, "name": name, "file_count": count}
        for cat_id, name, count in results
    ]