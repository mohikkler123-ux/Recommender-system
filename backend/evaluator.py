"""
evaluator.py — compute Precision@K, Recall@K, F1@K for recommendation outputs
Run standalone: python -m backend.evaluator
"""
import os
import json
import pandas as pd
from typing import List, Dict, Any
from backend.recommender import generate_recommendations
from backend.ranker import rank_recommendations

SYNTHETIC_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "synthetic")


# ─────────────────────────────────────────────────────────────
# Core metric functions
# ─────────────────────────────────────────────────────────────

def precision_at_k(recommended: List[str], relevant: List[str], k: int) -> float:
    """Of the top-K recommended items, what fraction are relevant?"""
    if k == 0 or not recommended:
        return 0.0
    top_k = recommended[:k]
    hits = sum(1 for item in top_k if item in relevant)
    return hits / k


def recall_at_k(recommended: List[str], relevant: List[str], k: int) -> float:
    """Of all relevant items, what fraction appear in top-K?"""
    if not relevant:
        return 0.0
    top_k = recommended[:k]
    hits = sum(1 for item in top_k if item in relevant)
    return hits / len(relevant)


def f1_at_k(recommended: List[str], relevant: List[str], k: int) -> float:
    p = precision_at_k(recommended, relevant, k)
    r = recall_at_k(recommended, relevant, k)
    if p + r == 0:
        return 0.0
    return 2 * p * r / (p + r)


def average_precision(recommended: List[str], relevant: List[str]) -> float:
    """Compute average precision for a single query."""
    if not relevant:
        return 0.0
    relevant_set = set(relevant)
    hits = 0
    precision_sum = 0.0
    for i, item in enumerate(recommended):
        if item in relevant_set:
            hits += 1
            precision_sum += hits / (i + 1)
    return precision_sum / len(relevant) if hits > 0 else 0.0


# ─────────────────────────────────────────────────────────────
# Batch evaluation
# ─────────────────────────────────────────────────────────────

def evaluate_all(cases: List[Dict], k: int = 3) -> Dict[str, float]:
    """
    cases: list of dicts with keys:
        - symptoms (list of str)
        - age (int)
        - gender (str)
        - ground_truth_tests (list of str)

    Returns: dict of aggregate metrics
    """
    p_scores, r_scores, f1_scores, ap_scores = [], [], [], []

    for case in cases:
        symptoms = case.get("symptoms", [])
        age = case.get("age", 30)
        gender = case.get("gender", "unknown")
        ground_truth = [t.strip().lower() for t in case.get("ground_truth_tests", [])]

        raw = generate_recommendations(symptoms, age=age, gender=gender)
        ranked = rank_recommendations(raw, top_k_tests=k + 3)

        recommended = [t.lower() for t in ranked.get("tests", [])]
        ground_truth_normalized = [t.lower() for t in ground_truth]

        p_scores.append(precision_at_k(recommended, ground_truth_normalized, k))
        r_scores.append(recall_at_k(recommended, ground_truth_normalized, k))
        f1_scores.append(f1_at_k(recommended, ground_truth_normalized, k))
        ap_scores.append(average_precision(recommended, ground_truth_normalized))

    return {
        f"Precision@{k}": round(sum(p_scores) / len(p_scores), 4) if p_scores else 0.0,
        f"Recall@{k}": round(sum(r_scores) / len(r_scores), 4) if r_scores else 0.0,
        f"F1@{k}": round(sum(f1_scores) / len(f1_scores), 4) if f1_scores else 0.0,
        "MAP": round(sum(ap_scores) / len(ap_scores), 4) if ap_scores else 0.0,
        "total_cases": len(cases),
    }


# ─────────────────────────────────────────────────────────────
# Load synthetic cases from CSV and run evaluation
# ─────────────────────────────────────────────────────────────

def run_evaluation(k: int = 3):
    path = os.path.join(SYNTHETIC_DIR, "synthetic_cases.csv")
    if not os.path.exists(path):
        print(f"[WARN] No synthetic cases found at {path}")
        print("       Run the synthetic dataset generator first.")
        return

    df = pd.read_csv(path)
    print(f"[INFO] Loaded {len(df)} evaluation cases")

    cases = []
    for _, row in df.iterrows():
        symptoms = [s.strip() for s in str(row.get("symptoms", "")).split(",") if s.strip()]
        ground_truth = [t.strip() for t in str(row.get("ground_truth_tests", "")).split(",") if t.strip()]
        cases.append({
            "symptoms": symptoms,
            "age": int(row.get("age", 30)),
            "gender": str(row.get("gender", "unknown")),
            "ground_truth_tests": ground_truth,
        })

    metrics = evaluate_all(cases, k=k)
    print(f"\n{'='*40}")
    print(f"  Evaluation Results (K={k})")
    print(f"{'='*40}")
    for metric, val in metrics.items():
        print(f"  {metric:<20}: {val}")
    print(f"{'='*40}\n")

    # Save results
    results_path = os.path.join(SYNTHETIC_DIR, "evaluation_results.json")
    with open(results_path, "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"[INFO] Saved evaluation results to {results_path}")

    return metrics


if __name__ == "__main__":
    run_evaluation(k=3)
