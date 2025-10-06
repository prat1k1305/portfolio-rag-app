# app/server/ingestion/ocr.py
# Optional OCR helper — uses tesseract via pytesseract (not installed by default).
# This is a placeholder for scanned PDFs (convert pages to images and OCR them).

def ocr_pdf_pages(pdf_path, **kwargs):
    """
    Convert PDF pages to images and run pytesseract. Implementation left as TODO.
    """
    raise NotImplementedError("OCR fallback not implemented. Install pytesseract and pillow and implement if needed.")
