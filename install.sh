#!/bin/bash

echo "📦 Mengaktifkan virtual environment..."
source venv/bin/activate

echo "⬇️ Menginstall Python dependencies..."
pip install --upgrade pip

pip install \
  PyPDF2 \
  python-docx \
  pandas \
  openpyxl \
  pillow \
  pytesseract \
  pdf2image \
  python-pptx \
  moviepy \
  openai-whisper

echo "🛠️ Memeriksa dan menginstall dependency sistem (via Homebrew)..."

# Cek dan install Homebrew jika belum ada
if ! command -v brew &> /dev/null; then
  echo "🍺 Homebrew tidak ditemukan. Silakan install Homebrew terlebih dahulu: https://brew.sh"
  exit 1
fi

# Install poppler
if ! brew list poppler &> /dev/null; then
  echo "📄 Menginstall poppler..."
  brew install poppler
else
  echo "📄 poppler sudah terinstall."
fi

# Install Tesseract
if ! brew list tesseract &> /dev/null; then
  echo "🔤 Menginstall tesseract (OCR)..."
  brew install tesseract
else
  echo "🔤 tesseract sudah terinstall."
fi

# Install bahasa Indonesia untuk Tesseract
if [ ! -f "/usr/local/share/tessdata/ind.traineddata" ]; then
  echo "🔡 Menginstall bahasa Indonesia untuk Tesseract..."
  brew install tesseract-lang
else
  echo "🔡 Bahasa Indonesia untuk Tesseract sudah ada."
fi

# Install ffmpeg
if ! brew list ffmpeg &> /dev/null; then
  echo "🎞️ Menginstall ffmpeg..."
  brew install ffmpeg
else
  echo "🎞️ ffmpeg sudah terinstall."
fi

echo "✅ Semua dependensi telah diinstall dengan sukses!"
