import re
from pathlib import Path
import fitz
from docx import Document
from .skill_extractor import extract_skills

def extract_text(path: str) -> tuple[str, int | None]:
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        with fitz.open(path) as doc:
            if doc.is_encrypted: raise ValueError("Password-protected PDFs are not supported")
            pages = len(doc)
            if pages == 0 or pages > 10: raise ValueError("PDF must contain 1–10 pages")
            text = "\n".join(page.get_text() for page in doc)
        if len(text.strip()) < 40: raise ValueError("No readable text found; scanned PDFs require OCR")
        return text, pages
    if suffix == ".docx":
        doc = Document(path)
        text = "\n".join(p.text for p in doc.paragraphs) + "\n" + "\n".join(" | ".join(c.text for c in row.cells) for table in doc.tables for row in table.rows)
        if len(text.strip()) < 40: raise ValueError("Document contains no readable text")
        return text, None
    raise ValueError("Only PDF and DOCX are supported")

def parse_resume(text: str) -> dict:
    lines = [re.sub(r"\s+", " ", x).strip() for x in text.splitlines() if x.strip()]
    email = next(iter(re.findall(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", text, re.I)), "")
    phone = next(iter(re.findall(r"(?:\+?\d[\d ()-]{7,}\d)", text)), "")
    name = next((x for x in lines[:8] if len(x.split()) in (2, 3, 4) and not re.search(r"@|resume|curriculum|linkedin|phone", x, re.I) and not re.search(r"\d", x)), "Not detected")
    education = next((x[:500] for x in lines if re.search(r"bachelor|master|b\.tech|m\.tech|bsc|msc|degree|university|college|ph\.d", x, re.I)), "")
    exp = re.search(r"(\d+(?:\.\d+)?)\+?\s+years?", text, re.I)
    return {"name": name[:160], "email": email[:254], "phone": phone[:50], "skills": extract_skills(text), "experience_years": float(exp.group(1)) if exp else 0.0, "education_text": education}
