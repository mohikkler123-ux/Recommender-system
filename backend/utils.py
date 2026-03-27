"""
utils.py — shared utility helpers used across the backend
"""
import re
from typing import List
from backend.mappings import normalize_symptom


def clean_symptom_list(symptoms: List[str]) -> List[str]:
    """Lowercase, strip whitespace, remove special characters, normalize aliases."""
    cleaned = []
    for s in symptoms:
        s = s.lower().strip()
        s = re.sub(r"[^a-z0-9 ]", "", s)
        s = normalize_symptom(s)
        if s:
            cleaned.append(s)
    return list(set(cleaned))  # deduplicate


def parse_age_group(age: int) -> str:
    """Convert numeric age into a descriptive group."""
    if age < 18:
        return "pediatric"
    elif age < 40:
        return "young_adult"
    elif age < 60:
        return "middle_aged"
    else:
        return "senior"


def format_recommendation_output(ranked_results: list) -> dict:
    """
    Convert ranked recommendation list into a clean dict for the web app.
    ranked_results: list of dicts from ranker.py
    """
    if not ranked_results:
        return {
            "tests": [],
            "specialists": [],
            "next_step": "Please consult a General Physician.",
            "explanation": "Insufficient symptom data to generate specific recommendations.",
        }

    top = ranked_results[0]  # top-scoring condition cluster
    tests = []
    specialists = set()
    explanations = []

    for r in ranked_results[:3]:  # use top 3 conditions
        tests.extend(r.get("tests", [])[:3])
        specialists.update(r.get("specialists", [])[:2])
        explanations.append(r.get("explanation", ""))

    # Deduplicate tests but preserve order
    seen = set()
    unique_tests = []
    for t in tests:
        if t not in seen:
            seen.add(t)
            unique_tests.append(t)

    return {
        "tests": unique_tests[:5],
        "specialists": list(specialists)[:3],
        "next_step": top.get("next_step", "Consult a General Physician."),
        "explanation": " | ".join([e for e in explanations if e])[:500],
        "matched_condition": top.get("condition_name", ""),
        "score": round(top.get("score", 0), 3),
    }
