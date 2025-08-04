from sqlalchemy import Column, String, Text, create_engine, Integer, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import relationship
import os

Base = declarative_base()

class FileMetadata(Base):
    __tablename__ = 'file_metadata'
    file_hash = Column(String, primary_key=True)
    filename = Column(String)
    filepath = Column(String)
    preview = Column(Text)
    filetype = Column(String, index=True, nullable=True)
    categories = relationship("Category", secondary="file_categories", backref="files")


class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(String, nullable=True)

class FileCategory(Base):
    __tablename__ = "file_categories"
    id = Column(Integer, primary_key=True)
    file_hash = Column(String, ForeignKey("file_metadata.file_hash"))
    category_id = Column(Integer, ForeignKey("categories.id"))
    

# Pastikan direktori database ada
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DB_DIR, exist_ok=True)

# Simpan ke dalam subfolder data/
DATABASE_URL = f"sqlite:///{os.path.join(DB_DIR, 'files.db')}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

# Buat tabel
Base.metadata.create_all(bind=engine)