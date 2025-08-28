from __future__ import annotations
import io
import re
from typing import Dict, Any, List

try:
    import pdfplumber  # type: ignore
except Exception:
    pdfplumber = None

try:
    import docx  # python-docx
except Exception:
    docx = None

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+\d{1,3}[- ]?)?(?:\(?\d{3}\)?[- ]?)?\d{3}[- ]?\d{4}")

# Minimal skill bank for demo (extend as needed)
SKILL_BANK = {
    "python","java","javascript","typescript","c++","c#","go","ruby","php",
    "sql","nosql","mysql","postgres","mongodb","redis","docker","kubernetes",
    "aws","gcp","azure","linux","git","rest","graphql","ml","machine learning",
    "deep learning","nlp","pandas","numpy","scikit-learn","tensorflow","pytorch",
    "spark","hadoop","airflow","ci/cd","terraform","ansible","selenium","react",
    "node","django","flask","fastapi"
}

def _read_pdf(file_bytes: bytes) -> str:
    if pdfplumber is None:
        return ""
    text_chunks: List[str] = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            text_chunks.append(text)
    return "\n".join(text_chunks)

def _read_docx(file_bytes: bytes) -> str:
    if docx is None:
        return ""
    document = docx.Document(io.BytesIO(file_bytes))
    return "\n".join(p.text for p in document.paragraphs)

def _read_txt(file_bytes: bytes) -> str:
    return file_bytes.decode("utf-8", errors="ignore")

def load_text_from_upload(upload) -> str:
    """Read text from an uploaded file-like object from Streamlit."""
    name = upload.name.lower()
    file_bytes = upload.read()
    if name.endswith(".pdf"):
        return _read_pdf(file_bytes)
    if name.endswith(".docx") or name.endswith(".doc"):
        return _read_docx(file_bytes)
    return _read_txt(file_bytes)

def extract_entities(text: str) -> Dict[str, Any]:
    """Very light entity extraction: name, email, phone, skills, exp years."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]

    # Email & phone
    emails = EMAIL_RE.findall(text)
    phones = PHONE_RE.findall(text)

    # Heuristic name: first 5 lines
    name = None
    for ln in lines[:5]:
        if EMAIL_RE.search(ln) or PHONE_RE.search(ln):
            continue
        if ln.lower() in {"resume","curriculum vitae","cv"}:
            continue
        if len(ln) > 60:
            continue
        if len(ln.split()) <= 6 and ln[0].isalpha():
            name = ln
            break

    # Skills
    skills_found: List[str] = []
    lower = text.lower()
    for sk in SKILL_BANK:
        if f" {sk} " in f" {lower} ":
            skills_found.append(sk)
    skills_found = sorted(set(skills_found))

    # Experience years (rough)
    exp_years = None
    m = re.search(r"(\d{1,2})\+?\s*(?:years|yrs)\s*(?:of)?\s*(?:experience|exp)", lower)
    if m:
        try:
            exp_years = float(m.group(1))
        except Exception:
            exp_years = None

    return {
        "name": name,
        "emails": list(dict.fromkeys(emails)),
        "phones": list(dict.fromkeys(phones)),
        "skills": skills_found,
        "experience_years": exp_years,
    }
