# app/server/utils/text_cleaning.py
import re

def clean_whitespace(text: str) -> str:
    return " ".join(text.split())

def redact_pii(text: str) -> str:
    # simple email/phone redaction (optional)
    text = re.sub(r"\b[\w\.-]+@[\w\.-]+\.\w{2,4}\b", "[REDACTED_EMAIL]", text)
    text = re.sub(r"\b(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{6,10}\b", "[REDACTED_PHONE]", text)
    return text
