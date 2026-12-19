import json
import os
import re
import fitz  # PyMuPDF
from docx import Document

ALLOWED_EXTENSIONS = {".pdf", ".docx"}


def allowed_file(filename: str) -> bool:
    return os.path.splitext(filename.lower())[1] in ALLOWED_EXTENSIONS


def extract_text_from_pdf(file_path: str) -> str:
    text_parts = []
    with fitz.open(file_path) as doc:
        for page in doc:
            text_parts.append(page.get_text("text"))
    return "\n".join(text_parts)


def extract_text_from_docx(file_path: str) -> str:
    doc = Document(file_path)
    parts = []
    for para in doc.paragraphs:
        if para.text:
            parts.append(para.text)
    # also read tables
    for table in doc.tables:
        for row in table.rows:
            row_text = [cell.text.strip() for cell in row.cells if cell.text and cell.text.strip()]
            if row_text:
                parts.append(" | ".join(row_text))
    return "\n".join(parts)


def extract_text(file_path: str) -> str:
    ext = os.path.splitext(file_path.lower())[1]
    if ext == ".pdf":
        text = extract_text_from_pdf(file_path)
    elif ext == ".docx":
        text = extract_text_from_docx(file_path)
    else:
        raise ValueError("Unsupported file format")
    # normalize whitespace
    text = text.replace("\x00", " ")
    text = re.sub(r"\r", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def _find_section_lines(text: str):
    lines = [l.strip() for l in text.splitlines()]
    # common headings
    headings = {
        "education": ["education", "academic background", "academics", "educational qualification", "qualification"],
        "projects": ["projects", "project experience", "academic projects", "personal projects"],
        "certifications": ["certifications", "certificates", "licenses", "courses & certifications", "achievements"],
        "skills": ["skills", "technical skills", "technical competencies"],
        "experience": ["experience", "work experience", "internship", "employment"],
    }
    indices = []
    for i, line in enumerate(lines):
        clean = re.sub(r"[^a-zA-Z &]", "", line).strip().lower()
        for key, variants in headings.items():
            if clean in variants or any(clean == v for v in variants):
                indices.append((i, key, line))
    indices.sort(key=lambda x: x[0])
    return lines, indices


def extract_section(text: str, section_name: str):
    lines, indices = _find_section_lines(text)
    start = None
    end = len(lines)
    for idx, (i, key, _) in enumerate(indices):
        if key == section_name and start is None:
            start = i + 1
            # find next heading
            for j, k, _ in indices[idx + 1:]:
                end = j
                break
            break
    if start is None:
        return []
    section_lines = [l for l in lines[start:end] if l]
    # filter out obvious bullets markers only
    cleaned = []
    for l in section_lines:
        l2 = re.sub(r"^[\-\u2022*\d.()\s]+", "", l).strip()
        if l2:
            cleaned.append(l2)
    # de-duplicate while preserving order
    seen = set()
    out = []
    for item in cleaned:
        k = item.lower()
        if k not in seen:
            seen.add(k)
            out.append(item)
    return out[:20]


def extract_education(text: str):
    items = extract_section(text, "education")
    if items:
        return items
    # fallback: look for degree keywords
    keywords = ["b.tech", "b.e", "bachelor", "master", "m.tech", "mca", "bca", "b.sc", "m.sc", "phd", "diploma", "university", "college"]
    results = []
    for line in text.splitlines():
        l = line.strip()
        if len(l) < 4:
            continue
        low = l.lower()
        if any(k in low for k in keywords):
            results.append(re.sub(r"^[\-\u2022*\d.()\s]+", "", l).strip())
    # dedupe
    seen = set()
    out = []
    for r in results:
        k = r.lower()
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out[:10]


def extract_projects(text: str):
    items = extract_section(text, "projects")
    return items[:15]


def extract_certifications(text: str):
    items = extract_section(text, "certifications")
    if items:
        return items
    keywords = ["certified", "certificate", "certification", "coursera", "udemy", "edx", "google", "microsoft", "aws"]
    results = []
    for line in text.splitlines():
        l = line.strip()
        low = l.lower()
        if any(k in low for k in keywords) and len(l) < 160:
            results.append(re.sub(r"^[\-\u2022*\d.()\s]+", "", l).strip())
    seen = set()
    out = []
    for r in results:
        k = r.lower()
        if k and k not in seen:
            seen.add(k)
            out.append(r)
    return out[:10]


def parse_resume(file_path: str) -> dict:
    text = extract_text(file_path)
    return {
        "text": text,
        "education": extract_education(text),
        "projects": extract_projects(text),
        "certifications": extract_certifications(text),
    }
