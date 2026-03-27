"""
ranker.py — takes raw recommendation results and produces final ranked output
"""
from typing import List, Dict, Any
from backend.utils import format_recommendation_output


def rank_recommendations(
    raw_results: List[Dict[str, Any]],
    top_k_conditions: int = 3,
    top_k_tests: int = 5,
) -> Dict[str, Any]:
    """
    Take raw scored results from recommender.py and produce final output.

    Steps:
        1. Keep only top_k_conditions clusters
        2. Aggregate tests across conditions (deduplicated, prioritized)
        3. Return clean output dict
    """
    if not raw_results:
        return {
            "tests": [],
            "specialists": [],
            "next_step": "Please consult a General Physician.",
            "explanation": "No matching condition patterns found.",
            "top_condition": None,
            "all_conditions": [],
        }

    top_conditions = raw_results[:top_k_conditions]

    # Aggregate and deduplicate tests preserving priority order
    test_scores: Dict[str, float] = {}
    for rank, result in enumerate(top_conditions):
        weight = 1.0 / (rank + 1)  # top result gets weight=1.0, next 0.5, etc.
        for i, test in enumerate(result.get("tests", [])):
            test_priority_weight = weight * (1.0 / (i + 1))
            if test not in test_scores:
                test_scores[test] = 0.0
            test_scores[test] += test_priority_weight

    ranked_tests = sorted(test_scores.keys(), key=lambda t: test_scores[t], reverse=True)

    # Aggregate specialists
    specialist_seen = set()
    ranked_specialists = []
    for result in top_conditions:
        for sp in result.get("specialist", []):
            if sp not in specialist_seen:
                specialist_seen.add(sp)
                ranked_specialists.append(sp)

    top = top_conditions[0]

    # build explanation
    matched_by_condition = [
        f"{r['condition_name']} (matched: {', '.join(r['matched_symptoms'])})"
        for r in top_conditions if r.get("matched_symptoms")
    ]
    explanation = "Recommendations based on: " + " | ".join(matched_by_condition)

    return {
        "tests": ranked_tests[:top_k_tests],
        "specialists": ranked_specialists[:3],
        "next_step": top.get("next_step", "Consult a General Physician."),
        "explanation": explanation,
        "top_condition": {
            "id": top["condition_id"],
            "name": top["condition_name"],
            "severity": top["severity"],
            "score": top["score"],
            "matched_symptoms": top["matched_symptoms"],
        },
        "all_conditions": [
            {
                "id": r["condition_id"],
                "name": r["condition_name"],
                "score": r["score"],
                "matched_symptoms": r["matched_symptoms"],
            }
            for r in top_conditions
        ],
    }
