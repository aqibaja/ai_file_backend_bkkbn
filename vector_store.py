# vector_store.py (refactor lengkap dan sinkronisasi instan setelah upload)

import os
import faiss
import numpy as np
import pickle
import re
from sqlalchemy.orm import Session
from databases.models import SessionLocal, FileMetadata
from embedding import get_embedding

# ==========================
# Konfigurasi dan Inisialisasi
# ==========================
EMBEDDING_DIM = 384
FAISS_INDEX_PATH = "embeddings/faiss.index"
META_PATH = "embeddings/metadata.pkl"

os.makedirs("embeddings", exist_ok=True)

# Gunakan cosine similarity (IndexFlatIP)
index = faiss.IndexFlatIP(EMBEDDING_DIM)
metadata = []

def normalize(vectors):
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

# ==========================
# 🔁 Load FAISS & Metadata
# ==========================
def load_vector_store():
    global index, metadata

    if os.path.exists(FAISS_INDEX_PATH):
        index = faiss.read_index(FAISS_INDEX_PATH)

    if os.path.exists(META_PATH):
        with open(META_PATH, "rb") as f:
            metadata = pickle.load(f)

    print("FAISS index size:", index.ntotal)
    print("Metadata size:", len(metadata))

# Panggil saat startup
load_vector_store()

# ==========================
# Utilitas Metadata & ID Map
# ==========================
def load_id_map():
    return {i: m.get("file_hash") for i, m in enumerate(metadata)}

def get_metadata(file_hash: str):
    for m in metadata:
        if m.get("file_hash") == file_hash:
            return m
    return None

# ==========================
# ➕ Tambah Vektor Baru
# ==========================
def add_vector(vector: np.ndarray, meta: dict):
    global index, metadata
    vec = normalize(np.array([vector], dtype="float32"))
    index.add(vec)
    metadata.append(meta)
    save_vector_store()

# ==========================
# 💾 Simpan ke Disk
# ==========================
def save_vector_store():
    faiss.write_index(index, FAISS_INDEX_PATH)
    with open(META_PATH, "wb") as f:
        pickle.dump(metadata, f)

# ==========================
# 🔍 Pencarian
# ==========================
def compute_boosted_score(score, preview_hits, filename_hits):
    boosted = float(score)
    boosted += 0.05 * preview_hits
    boosted += 0.10 * filename_hits
    return boosted

def search_vector_store(query: str, top_k: int = 100, page: int = 1, size: int = 10):
    query_embedding = get_embedding(query)
    query_embedding_np = normalize(np.array([query_embedding], dtype="float32"))

    scores, indices = index.search(query_embedding_np, top_k)
    results = []

    id_map = load_id_map()
    query_words = re.findall(r"\w+", query.lower())

    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue

        file_hash = id_map.get(idx)
        if not file_hash:
            continue

        meta = get_metadata(file_hash)
        if not meta:
            continue

        preview = meta.get("preview", "").lower()
        filename = meta.get("filename", "").lower()
        preview_hits = sum(1 for word in query_words if word in preview)
        filename_hits = sum(1 for word in query_words if word in filename)
        literal_match = preview_hits > 0 or filename_hits > 0

        boosted_score = compute_boosted_score(score, preview_hits, filename_hits)

        results.append({
            "score": round(float(score), 4),
            "boosted_score": round(float(boosted_score), 2),
            "metadata": meta,
            "literal_match": literal_match,
            "preview_hits": preview_hits,
            "filename_hits": filename_hits
        })

    results.sort(key=lambda x: x["boosted_score"], reverse=True)
    start = (page - 1) * size
    end = start + size


    return {
        "page": page,
        "size": size,
        "total_results": len(results),
        "results": results[start:end]
    }

# ==========================
# ❌ Hapus File dari Index
# ==========================
def delete_from_vector_store(file_hash: str):
    global index, metadata

    new_index = faiss.IndexFlatIP(EMBEDDING_DIM)
    new_metadata = []

    for i, meta in enumerate(metadata):
        if meta.get("file_hash") != file_hash:
            vec = index.reconstruct(i)
            new_index.add(np.array([vec]))
            new_metadata.append(meta)

    index = new_index
    metadata = new_metadata
    save_vector_store()

# ==========================
# 🔄 Resync dari DB
# ==========================
def reset_faiss():
    global index, metadata
    print("Resetting FAISS index from DB...")

    index = faiss.IndexFlatIP(EMBEDDING_DIM)
    metadata.clear()

    db: Session = SessionLocal()
    files = db.query(FileMetadata).all()

    for file in files:
        embedding = get_embedding(file.preview)
        normalized_embedding = normalize(np.array([embedding], dtype="float32"))
        index.add(normalized_embedding)
        metadata.append({
            "filename": file.filename,
            "filepath": file.filepath,
            "preview": file.preview,
            "file_hash": file.file_hash,
        })

    db.close()
    save_vector_store()

    return {
        "status": "resync complete",
        "files_synced": len(files),
        "total_in_faiss": index.ntotal
    }

# ==========================
# 🧪 Cek Perbedaan DB & FAISS
# ==========================
def get_db_faiss_mismatch():
    db: Session = SessionLocal()
    db_files = db.query(FileMetadata).all()
    db.close()

    db_hashes = set(f.file_hash for f in db_files)
    faiss_hashes = set(m.get("file_hash") for m in metadata if m.get("file_hash"))

    return {
        "only_in_db": list(db_hashes - faiss_hashes),
        "only_in_faiss": list(faiss_hashes - db_hashes),
        "total_in_db": len(db_hashes),
        "total_in_faiss": len(faiss_hashes),
    }

def add_to_index_from_file(file_path: str, metadata: dict):
    global index
    vectors = embed_pdf(file_path)

    id_map = load_id_map()
    next_id = max(id_map.keys(), default=-1) + 1

    for i, item in enumerate(vectors):
        vec = np.array([item["embedding"]], dtype="float32")
        index.add(vec)
        id_map[next_id] = metadata["file_hash"]
        next_id += 1

    save_vector_store()
    save_id_map(id_map)
