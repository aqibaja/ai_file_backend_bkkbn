import faiss
import json
import os
import numpy as np

# Lokasi file vector dan id_map
VECTOR_STORE_PATH = "vector_store.index"
ID_MAP_PATH = "id_map.json"

def load_vector_store():
    """
    Memuat FAISS index dan peta ID (id_map) dari file.
    Jika tidak tersedia, akan membuat index baru kosong dan id_map kosong.
    """
    if os.path.exists(VECTOR_STORE_PATH):
        index = faiss.read_index(VECTOR_STORE_PATH)
        print(f"[INFO] Loaded FAISS index from {VECTOR_STORE_PATH}")
    else:
        # Buat index kosong
        dim = 1536  # Ganti jika dimensi embedding berbeda
        index = faiss.IndexFlatL2(dim)
        print(f"[INFO] Created empty FAISS index with dimension {dim}")

    if os.path.exists(ID_MAP_PATH):
        with open(ID_MAP_PATH, "r") as f:
            id_map = json.load(f)
        # Konversi key ke int karena JSON hanya simpan sebagai string
        id_map = {int(k): v for k, v in id_map.items()}
    else:
        id_map = {}
        print("[INFO] Created empty id_map")

    return index, id_map
