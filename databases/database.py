from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from databases.models import FileMetadata  # pastikan ini sudah didefinisikan
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent  # naik satu level dari database.py
DATABASE_PATH = BASE_DIR / "databases" / "data" / "files.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # penting untuk SQLite
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()