# app/server/ingestion/parsers.py
from pdfminer.high_level import extract_text
from pathlib import Path

def parse_pdf_to_text(pdf_path: Path) -> str:
    """
    Extract text from PDF using pdfminer. For scanned PDFs, use OCR pipeline (ocr.py).
    """
    try:
        return extract_text(str(pdf_path)) or ""
    except Exception:
        # fallback to empty string if extraction fails
        return ""
