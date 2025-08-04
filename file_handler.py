import os
from PyPDF2 import PdfReader
from docx import Document
import pandas as pd
from PIL import Image
import pytesseract
from pdf2image import convert_from_path
from pptx import Presentation
from mimetypes import guess_type
from moviepy import VideoFileClip
import whisper
import warnings
warnings.filterwarnings("ignore", message="FP16 is not supported on CPU.*")

def extract_text_from_file(filepath: str) -> str:
    ext = os.path.splitext(filepath)[1].lower()

    try:
        if ext == ".pdf":
            text = ""
            reader = PdfReader(filepath)
            for page in reader.pages:
                page_text = page.extract_text() or ""
                text += page_text
            if text.strip():
                return text

            # fallback OCR for scanned PDFs
            images = convert_from_path(filepath)
            return "\n".join([pytesseract.image_to_string(img, lang="ind+eng") for img in images])

        elif ext == ".docx":
            doc = Document(filepath)
            return "\n".join([para.text for para in doc.paragraphs])

        elif ext in [".xlsx", ".xls"]:
            dfs = pd.read_excel(filepath, sheet_name=None)
            text = ""
            for sheet_name, df in dfs.items():
                text += f"--- Sheet: {sheet_name} ---\n"
                text += df.to_string(index=False, header=True)
            return text

        elif ext in [".png", ".jpg", ".jpeg", ".bmp"]:
            image = Image.open(filepath)
            return pytesseract.image_to_string(image, lang="ind+eng")

        elif ext in [".txt", ".md"]:
            with open(filepath, "r", encoding="utf-8") as f:
                return f.read()

        elif ext == ".pptx":
            prs = Presentation(filepath)
            text = ""
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + "\n"
            return text.strip()

        elif ext in [".mp4", ".mov", ".avi", ".mkv"]:
            clip = VideoFileClip(filepath)
            clip = clip.subclipped(0, min(300, clip.duration))

            import tempfile
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                audio_path = tmp.name
                clip.audio.write_audiofile(audio_path)

            model = whisper.load_model("base")
            result = model.transcribe(audio_path, language="id")

            os.remove(audio_path)
            return result["text"]

        else:
            return "[Unsupported file type]"

    except Exception as e:
        print(f"[ERROR extracting {filepath}]: {e}")
        return "[Error reading file]"
