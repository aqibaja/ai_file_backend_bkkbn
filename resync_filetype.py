import os
from database import SessionLocal
from models import FileMetadata

def detect_filetype(filename):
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

def resync_filetypes():
    db = SessionLocal()
    files = db.query(FileMetadata).all()
    updated = 0
    for f in files:
        if not f.filetype:
            f.filetype = detect_filetype(f.filename)
            updated += 1
    db.commit()
    db.close()
    print(f"Updated {updated} file(s) with filetype.")

if __name__ == "__main__":
    resync_filetypes()
