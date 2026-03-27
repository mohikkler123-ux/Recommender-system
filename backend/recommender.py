"""
recommender.py — core recommendation engine
Matches patient input against condition clusters and generates recommendations.
"""
from typing import List, Dict, Any
from backend.mappings import (
    CONDITION_CLUSTERS, TEST_MAPPING, SPECIALIST_MAPPING,
    normalize_symptom, get_next_step
)
from backend.utils import clean_symptom_list, parse_age_group


# ─────────────────────────────────────────────────────────────
# Scoring functions
# ─────────────────────────────────────────────────────────────

def symptom_match_score(user_symptoms: List[str], cluster_symptoms: List[str]) -> float:
    """Jaccard-style overlap score between user symptoms and cluster symptoms."""
    user_set = set(user_symptoms)
    cluster_set = set(cluster_symptoms)
    intersection = user_set & cluster_set
    if not cluster_set:
        return 0.0
    # Weighted: how many cluster symptoms does user have
    precision = len(intersection) / len(cluster_set)
    recall = len(intersection) / len(user_set) if user_set else 0.0
    if precision + recall == 0:
        return 0.0
    f1 = 2 * precision * recall / (precision + recall)
    return round(f1, 4)


def severity_boost(severity: str) -> float:
    """Higher severity clusters get a mild boost to surface urgent conditions."""
    return {"high": 0.1, "medium": 0.05, "low": 0.0}.get(severity, 0.0)


def profile_boost(age_group: str, gender: str, condition_id: str) -> float:
    """
    Domain-knowledge micro-boosts for age/gender + condition combos.
    Keep small so symptom matching remains dominant.
    """
    boosts = {
        ("senior", "CARDIAC"): 0.08,
        ("senior", "ENDOCRINE"): 0.06,
        ("middle_aged", "CARDIAC"): 0.05,
        ("middle_aged", "ENDOCRINE"): 0.04,
        ("young_adult", "INFECTION"): 0.03,
        ("pediatric", "INFECTION"): 0.05,
        ("pediatric", "ENT"): 0.04,
    }
    return boosts.get((age_group, condition_id), 0.0)


# ─────────────────────────────────────────────────────────────
# Main recommendation function
# ─────────────────────────────────────────────────────────────

def generate_recommendations(
    symptoms: List[str],
    age: int = 30,
    gender: str = "unknown",
    history: str = "",
) -> List[Dict[str, Any]]:
    """
    Main entry point.
    Returns a ranked list of condition cluster results (sorted by score desc).

    Each result dict contains:
        - condition_id, condition_name, severity
        - score
        - matched_symptoms
        - tests, specialists, next_step, explanation
    """
    # 1. Clean symptom input
    clean_symptoms = clean_symptom_list(symptoms)
    age_group = parse_age_group(age)
    gender = gender.strip().lower() if gender else "unknown"

    if not clean_symptoms:
        return []

    results = []

    for cluster in CONDITION_CLUSTERS:
        cid = cluster["id"]
        cluster_symptoms = cluster["symptoms"]
        severity = cluster["severity"]

        # 2. Symptom match score
        sym_score = symptom_match_score(clean_symptoms, cluster_symptoms)

        if sym_score == 0.0:
            continue  # No match at all — skip

        # 3. Other scoring factors
        sev_boost = severity_boost(severity)
        prof_boost = profile_boost(age_group, gender, cid)

        final_score = sym_score + sev_boost + prof_boost

        matched = [s for s in clean_symptoms if s in cluster_symptoms]

        test_info = TEST_MAPPING.get(cid, {"tests": [], "explanation": ""})
        specialists = SPECIALIST_MAPPING.get(cid, ["General Physician"])
        next_step = get_next_step(cid, severity)

        results.append({
            "condition_id": cid,
            "condition_name": cluster["name"],
            "severity": severity,
            "score": round(final_score, 4),
            "matched_symptoms": matched,
            "tests": test_info["tests"],
            "specialist": specialists,
            "next_step": next_step,
            "explanation": test_info.get("explanation", ""),
        })

    # 4. Sort by score descending
    results.sort(key=lambda x: x["score"], reverse=True)

    return results


# ─────────────────────────────────────────────────────────────
# Quick test
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_symptoms = ["chest pain", "breathlessness", "fatigue"]
    results = generate_recommendations(test_symptoms, age=45, gender="male")
    for r in results[:3]:
        print(f"\n{r['condition_name']} | Score: {r['score']}")
        print(f"  Tests: {r['tests'][:3]}")
        print(f"  Specialist: {r['specialist']}")
        print(f"  Next step: {r['next_step']}")
