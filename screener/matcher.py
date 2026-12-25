"""Score resumes against a job description and explain every score."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .parser import EDU_RANK, Resume, anonymise, education_level, parse_resume, read_text
from .skills import extract_skills

DEFAULT_WEIGHTS = {"required_skills": 0.45, "nice_skills": 0.15, "similarity": 0.25, "experience": 0.10,
                   "education": 0.05}


@dataclass
class Job:
    title: str
    text: str
    required_groups: list  # each group is a set of alternatives, e.g. {"power bi", "tableau"}
    nice_skills: set
    min_years: float = 0.0
    min_education: str = "none"

    @property
    def required_skills(self) -> set:
        return set().union(*self.required_groups) if self.required_groups else set()

    @classmethod
    def from_text(cls, text: str, title: str | None = None) -> "Job":
        """Lines under a heading containing 'required' or 'must' are required skills;
        lines under 'nice' or 'bonus' or 'preferred' are nice to have. Without headings,
        every detected skill is treated as required. A line such as 'Power BI or Tableau'
        becomes one requirement satisfied by either skill."""
        groups, nice, section = [], set(), None
        for line in text.splitlines():
            low = line.lower().strip()
            if re.match(r"^(#+\s*)?.*\b(required|requirements|must have|must)\b.*:?$", low) and len(low) < 60:
                section = "req"
                continue
            if re.match(r"^(#+\s*)?.*\b(nice to have|bonus|preferred|plus)\b.*:?$", low) and len(low) < 60:
                section = "nice"
                continue
            if section == "req":
                found = extract_skills(line)
                if len(found) > 1 and re.search(r"\bor\b|/", low):
                    groups.append(found)
                else:
                    groups.extend({s} for s in found)
            elif section == "nice":
                nice |= extract_skills(line)
        if not groups:
            groups = [{s} for s in sorted(extract_skills(text))]
        required = set().union(*groups) if groups else set()
        years = re.search(r"(\d{1,2})\+?\s*(?:years?|yrs?)", text, re.IGNORECASE)
        first_line = text.strip().splitlines()[0].lstrip("# ").strip() if text.strip() else "Job"
        return cls(title or first_line, text, groups, nice - required,
                   float(years.group(1)) if years else 0.0, education_level(text))


@dataclass
class Match:
    candidate: str
    score: float
    breakdown: dict
    matched_required: list
    missing_required: list
    matched_nice: list
    years_experience: float
    education: str
    email: str | None = None
    notes: list = field(default_factory=list)


class Screener:
    def __init__(self, job: Job, weights: dict | None = None, anonymise_text: bool = True):
        self.job = job
        self.weights = weights or DEFAULT_WEIGHTS
        self.anonymise = anonymise_text

    def score_all(self, resumes: list[Resume]) -> list[Match]:
        docs = [anonymise(r.text) if self.anonymise else r.text for r in resumes]
        vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        matrix = vec.fit_transform([self.job.text] + docs)
        sims = cosine_similarity(matrix[0], matrix[1:]).ravel()
        top = max(sims.max(), 1e-9)
        return sorted((self._score(r, s / top) for r, s in zip(resumes, sims)), key=lambda m: m.score, reverse=True)

    def _score(self, r: Resume, similarity: float) -> Match:
        job = self.job
        met = [g for g in job.required_groups if g & r.skills]
        unmet = [g for g in job.required_groups if not g & r.skills]
        req_hit = sorted(" or ".join(sorted(g & r.skills)) for g in met)
        req_miss = sorted(" or ".join(sorted(g)) for g in unmet)
        nice_hit = sorted(job.nice_skills & r.skills)
        parts = {
            "required_skills": len(met) / len(job.required_groups) if job.required_groups else 1.0,
            "nice_skills": len(nice_hit) / len(job.nice_skills) if job.nice_skills else 1.0,
            "similarity": float(similarity),
            "experience": min(r.years_experience / job.min_years, 1.0) if job.min_years else 1.0,
            "education": 1.0 if EDU_RANK[r.education] >= EDU_RANK[job.min_education] else 0.5,
        }
        score = 100 * sum(self.weights[k] * v for k, v in parts.items())
        notes = []
        if job.min_years and r.years_experience < job.min_years:
            notes.append(f"{r.years_experience:g} years experience, job asks for {job.min_years:g}")
        if req_miss:
            notes.append("missing: " + ", ".join(req_miss))
        return Match(r.name, round(score, 1), {k: round(v, 3) for k, v in parts.items()}, req_hit, req_miss,
                     nice_hit, r.years_experience, r.education, r.email, notes)


def load_resumes(folder: str | Path) -> list[Resume]:
    folder = Path(folder)
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".txt", ".md", ".pdf", ".docx"))
    return [parse_resume(read_text(p), p.stem) for p in files]
