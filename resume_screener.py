from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional

from prompts import SYSTEM_PROMPT, SCORING_PROMPT

try:
    from openai import OpenAI
except Exception:  # pragma: no cover
    OpenAI = None


@dataclass
class ScreeningResult:
    candidate_name: str
    score: int
    recommendation: str
    matched_skills: List[str]
    strengths: List[str]
    gaps: List[str]
    explanation: str
    method: str = "genai"


def extract_name(text: str, filename: str = "") -> str:
    """Best-effort name extraction for demo data and simple resumes."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if lines:
        first = re.sub(r"[^A-Za-z .'-]", "", lines[0]).strip()
        if 2 <= len(first.split()) <= 4 and len(first) <= 60:
            return first
    if filename:
        return os.path.splitext(os.path.basename(filename))[0].replace("_", " ").title()
    return "Unknown"


def read_text_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def extract_text_from_upload(uploaded_file: Any) -> str:
    """Extract text from txt, pdf, or docx Streamlit uploads."""
    name = uploaded_file.name.lower()
    if name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")

    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(uploaded_file)
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise ValueError(f"Could not read PDF file {uploaded_file.name}: {exc}")

    if name.endswith(".docx"):
        try:
            import docx
            doc = docx.Document(uploaded_file)
            return "\n".join(p.text for p in doc.paragraphs)
        except Exception as exc:
            raise ValueError(f"Could not read DOCX file {uploaded_file.name}: {exc}")

    raise ValueError("Unsupported file type. Please upload TXT, PDF, or DOCX files.")


def baseline_keyword_score(resume_text: str, job_description: str, filename: str = "") -> ScreeningResult:
    """Simple baseline: weighted keyword matching plus minimal explanation."""
    text = resume_text.lower()
    jd = job_description.lower()

    weighted_keywords = {
        "sql": 12,
        "excel": 10,
        "python": 10,
        "power bi": 8,
        "tableau": 8,
        "dashboard": 8,
        "data cleaning": 8,
        "data analysis": 8,
        "analytics": 6,
        "report": 5,
        "presentation": 5,
        "stakeholder": 5,
        "internship": 5,
        "finance": 4,
        "operations": 4,
        "statistics": 4,
        "pandas": 5,
        "visualization": 5,
    }

    matched = []
    score = 0
    for kw, weight in weighted_keywords.items():
        if kw in text and (kw in jd or kw in ["internship", "finance", "operations", "statistics", "pandas"]):
            matched.append(kw)
            score += weight

    if re.search(r"\b(increased|reduced|improved|saved|automated|built|created|analyzed)\b", text):
        score += 8
    if re.search(r"\b\d+%|\$\d+|\d+ hours|\d+ resumes|\d+ records\b", text):
        score += 7
    if len(text.split()) < 80:
        score -= 8

    score = max(0, min(100, score))
    recommendation = _recommendation_from_score(score)
    name = extract_name(resume_text, filename)
    gaps = []
    for core in ["sql", "excel", "python", "dashboard"]:
        if core not in text:
            gaps.append(f"No clear evidence of {core}")
    if not gaps:
        gaps = ["Baseline cannot evaluate depth of experience"]

    return ScreeningResult(
        candidate_name=name,
        score=score,
        recommendation=recommendation,
        matched_skills=matched[:8],
        strengths=[f"Matched {len(matched)} relevant keywords", "Fast and transparent baseline"],
        gaps=gaps[:3],
        explanation="Baseline score is based on weighted keyword overlap and simple evidence checks. It is useful as a status quo comparison but cannot reliably understand context or transferable experience.",
        method="baseline_keyword",
    )


def _recommendation_from_score(score: int) -> str:
    if score >= 80:
        return "Strong interview"
    if score >= 65:
        return "Possible interview"
    if score >= 45:
        return "Hold"
    return "Not recommended"


def _safe_json_loads(raw: str) -> Dict[str, Any]:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?", "", raw).strip()
        raw = re.sub(r"```$", "", raw).strip()
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        raw = match.group(0)
    return json.loads(raw)


def genai_score_resume(
    resume_text: str,
    job_description: str,
    filename: str = "",
    model: str = "gpt-4o-mini",
    api_key: Optional[str] = None,
) -> ScreeningResult:
    """Score one resume with an OpenAI-compatible chat model."""
    if OpenAI is None:
        raise RuntimeError("OpenAI package is not installed. Run: pip install -r requirements.txt")

    key = api_key or os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY is missing. Add it to your environment or .env file.")

    client = OpenAI(api_key=key)
    prompt = SCORING_PROMPT.format(job_description=job_description, resume_text=resume_text[:12000])
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.0,
        response_format={"type": "json_object"},
    )
    data = _safe_json_loads(response.choices[0].message.content or "{}")

    score = int(max(0, min(100, data.get("score", 0))))
    return ScreeningResult(
        candidate_name=data.get("candidate_name") or extract_name(resume_text, filename),
        score=score,
        recommendation=data.get("recommendation") or _recommendation_from_score(score),
        matched_skills=list(data.get("matched_skills") or [])[:10],
        strengths=list(data.get("strengths") or [])[:5],
        gaps=list(data.get("gaps") or [])[:5],
        explanation=str(data.get("explanation") or "No explanation returned."),
        method="genai",
    )


def rank_results(results: List[ScreeningResult]) -> List[ScreeningResult]:
    return sorted(results, key=lambda r: r.score, reverse=True)


def results_to_dicts(results: List[ScreeningResult]) -> List[Dict[str, Any]]:
    rows = []
    for rank, result in enumerate(rank_results(results), start=1):
        row = asdict(result)
        row["rank"] = rank
        row["matched_skills"] = ", ".join(result.matched_skills)
        row["strengths"] = "; ".join(result.strengths)
        row["gaps"] = "; ".join(result.gaps)
        rows.append(row)
    return rows
