"""Lightweight, non-generative resume self-review for the public demo."""
import io
import re
from pathlib import Path

import pdfplumber
from sklearn.feature_extraction.text import TfidfVectorizer

from skills import SKILLS

MAX_PDF_BYTES = 2 * 1024 * 1024
MAX_PDF_PAGES = 6
MAX_TEXT_CHARS = 20000

ALIASES = {"nodejs": ["node.js", "node js"], "machine learning": ["machine-learning"],
           "deep learning": ["deep-learning"], "power bi": ["powerbi"]}


def extract_skills(text):
    normalized = " ".join(text.casefold().split())
    found = []
    for skill in SKILLS:
        variants = [skill, *ALIASES.get(skill, [])]
        if any(re.search(r"(?<!\w)" + re.escape(v.casefold()) + r"(?!\w)", normalized)
               for v in variants):
            found.append(skill)
    return sorted(set(found))


def extract_pdf_text(raw):
    if len(raw) > MAX_PDF_BYTES:
        raise ValueError("Use a PDF no larger than 2 MB.")
    try:
        with pdfplumber.open(io.BytesIO(raw)) as pdf:
            if len(pdf.pages) > MAX_PDF_PAGES:
                raise ValueError("Use a PDF of six pages or fewer.")
            text = "\n".join(page.extract_text() or "" for page in pdf.pages).strip()
    except ValueError:
        raise
    except Exception:
        raise ValueError("Could not read this PDF. Try a text-based PDF or paste text instead.") from None
    if not text:
        raise ValueError("No extractable text found. Scanned PDFs need OCR first.")
    if len(text) > MAX_TEXT_CHARS:
        raise ValueError("The document text is too long. Use a shorter redacted sample.")
    return text


def review(resume, job):
    resume, job = resume.strip(), job.strip()
    if not resume or not job:
        raise ValueError("Enter both resume and job description text.")
    if max(len(resume), len(job)) > MAX_TEXT_CHARS:
        raise ValueError("Use at most 20,000 characters per text.")
    resume_skills = set(extract_skills(resume))
    job_skills = set(extract_skills(job))
    matched = sorted(resume_skills & job_skills)
    missing = sorted(job_skills - resume_skills)
    try:
        vectors = TfidfVectorizer(ngram_range=(1, 2), stop_words="english").fit_transform([resume, job])
        similarity = float((vectors[0] @ vectors[1].T).toarray()[0, 0])
        similarity = round(max(0.0, min(1.0, similarity)) * 100, 1)
    except ValueError:
        similarity = 0.0
    coverage = round(len(matched) / len(job_skills) * 100, 1) if job_skills else None
    suggestions = []
    if matched:
        suggestions.append("Highlight evidence of these matching skills: " + ", ".join(matched) + ".")
    if missing:
        suggestions.append("Review these job skills not detected in the resume: " + ", ".join(missing) + ". Only add skills you genuinely possess; otherwise consider learning them.")
    if not job_skills:
        suggestions.append("No job skills from the supported vocabulary were found. Review the job description manually.")
    suggestions.append("Use concise project bullets with concrete outcomes and accurate tools or technologies.")
    suggestions.append("Review important requirements manually; this demo does not infer experience, eligibility, or hiring outcomes.")
    return {"text_similarity": similarity, "skill_coverage": coverage,
            "resume_skills": sorted(resume_skills), "job_skills": sorted(job_skills),
            "matched": matched, "missing": missing, "suggestions": suggestions}
