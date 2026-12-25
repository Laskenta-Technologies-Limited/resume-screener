"""Read resumes and pull out structured fields."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from .skills import extract_skills

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(?:\+?234|0)[789][01]\d[\s-]?\d{3}[\s-]?\d{4}|\+?\d[\d\s-]{8,14}\d")
YEARS_RE = re.compile(r"(\d{1,2})\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)", re.IGNORECASE)
RANGE_RE = re.compile(r"((?:19|20)\d{2})\s*(?:-|to|–|—)\s*((?:19|20)\d{2}|present|current|date|now)", re.IGNORECASE)
EDUCATION_LEVELS = [
    ("phd", r"\bph\.?d\b|doctorate"),
    ("masters", r"\bm\.?sc\b|\bmasters?\b|\bmba\b|\bm\.?eng\b|\bm\.?a\b"),
    ("bachelors", r"\bb\.?sc\b|\bbachelor|\bb\.?eng\b|\bb\.?tech\b|\bb\.?a\b|\bhnd\b"),
    ("diploma", r"\bond\b|\bdiploma\b|\bnd\b"),
]
EDU_RANK = {"none": 0, "diploma": 1, "bachelors": 2, "masters": 3, "phd": 4}


@dataclass
class Resume:
    name: str
    text: str
    email: str | None = None
    phone: str | None = None
    years_experience: float = 0.0
    education: str = "none"
    skills: set = field(default_factory=set)


def read_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("Install pypdf to read PDF resumes: pip install pypdf") from exc
        return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    if suffix == ".docx":
        try:
            import docx
        except ImportError as exc:
            raise RuntimeError("Install python-docx to read Word resumes: pip install python-docx") from exc
        return "\n".join(p.text for p in docx.Document(str(path)).paragraphs)
    return path.read_text(encoding="utf-8", errors="ignore")


def estimate_years(text: str) -> float:
    stated = [int(m) for m in YEARS_RE.findall(text)]
    if stated:
        return float(max(stated))
    this_year = date.today().year
    spans = []
    for start, end in RANGE_RE.findall(text):
        end_year = this_year if not end.isdigit() else int(end)
        if int(start) <= end_year:
            spans.append((int(start), end_year))
    if not spans:
        return 0.0
    # merge overlapping roles so parallel jobs are not double counted
    spans.sort()
    total, (cur_s, cur_e) = 0, spans[0]
    for s, e in spans[1:]:
        if s <= cur_e:
            cur_e = max(cur_e, e)
        else:
            total += cur_e - cur_s
            cur_s, cur_e = s, e
    total += cur_e - cur_s
    return float(total)


def education_level(text: str) -> str:
    lower = text.lower()
    for level, pattern in EDUCATION_LEVELS:
        if re.search(pattern, lower):
            return level
    return "none"


def parse_resume(text: str, name: str = "candidate") -> Resume:
    email = EMAIL_RE.search(text)
    phone = PHONE_RE.search(text)
    return Resume(name=name, text=text, email=email.group(0) if email else None,
                  phone=phone.group(0).strip() if phone else None, years_experience=estimate_years(text),
                  education=education_level(text), skills=extract_skills(text))


def anonymise(text: str) -> str:
    """Remove contact details, first line (usually the name) and gendered words to reduce bias."""
    lines = text.strip().splitlines()
    body = "\n".join(lines[1:]) if len(lines) > 1 else text
    body = EMAIL_RE.sub(" ", body)
    body = PHONE_RE.sub(" ", body)
    body = re.sub(r"\b(he|she|him|her|his|hers|mr|mrs|miss|ms|male|female|married|single)\b", " ", body,
                  flags=re.IGNORECASE)
    body = re.sub(r"\b(date of birth|dob|age|marital status|religion|state of origin)\b[^\n]*", " ", body,
                  flags=re.IGNORECASE)
    return body
