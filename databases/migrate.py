from sqlalchemy import create_engine, text
from database import DATABASE_URL

def migrate_add_filetype_column():
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    with engine.connect() as conn:
        print("Menambahkan kolom 'filetype'...")
        # Cek apakah kolom 'filetype' sudah ada
        existing_cols = conn.execute(text("PRAGMA table_info(file_metadata)")).fetchall()
        col_names = [col[1] for col in existing_cols]
        if "filetype" not in col_names:
            conn.execute(text("ALTER TABLE file_metadata ADD COLUMN filetype TEXT"))
            print("Kolom 'filetype' berhasil ditambahkan.")
        else:
            print("Kolom 'filetype' sudah ada.")

if __name__ == "__main__":
    migrate_add_filetype_column()
