"""
generate_eval_data.py — creates synthetic patient cases for evaluation.
Uses the unified disease-symptom corpus to generate realistic cases with ground truth.

Run: python -m backend.generate_eval_data
"""
import os
import random
import pandas as pd
from backend.mappings import TEST_MAPPING, SPECIALIST_MAPPING, CONDITION_CLUSTERS

PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
SYNTHETIC_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "synthetic")

def get_condition_group_for_disease(disease: str, symptoms: list) -> str:
    """Guess the parent CONDITION_CLUSTER for a specific disease based on symptom overlap."""
    best_match = "INFECTION" # fallback
    best_score = -1

    disease_symptoms = set(symptoms)

    for cluster in CONDITION_CLUSTERS:
        cluster_symptoms = set(cluster["symptoms"])
        overlap = len(disease_symptoms & cluster_symptoms)
        if overlap > best_score:
            best_score = overlap
            best_match = cluster["id"]

    # Hardcode some obvious ones if overlap fails
    if "heart" in disease or "hypertension" in disease: return "CARDIAC"
    if "asthma" in disease or "pneumonia" in disease: return "RESPIRATORY"
    if "diabetes" in disease or "thyroid" in disease: return "ENDOCRINE"
    if "osteo" in disease or "arthritis" in disease: return "MUSCULOSKELETAL"

    return best_match

def run():
    os.makedirs(SYNTHETIC_DIR, exist_ok=True)
    corpus_path = os.path.join(PROCESSED_DIR, "disease_symptom_combined.csv")

    if not os.path.exists(corpus_path):
        print(f"[ERROR] {corpus_path} not found. Run preprocess.py first.")
        return

    df = pd.read_csv(corpus_path)
    random.seed(101)

    cases = []
    # Generate 200 synthetic evaluation cases
    for i in range(200):
        # Pick a random row from the corpus
        row = df.sample(1).iloc[0]
        disease = str(row["disease"])
        all_symptoms = [s.strip() for s in str(row["symptoms_normalized"]).split(",") if s.strip()]

        if len(all_symptoms) < 2:
            continue

        # Patient naturally might only mention a subset of their symptoms (3 to 6)
        num_to_pick = min(len(all_symptoms), random.randint(3, 6))
        patient_symptoms = random.sample(all_symptoms, num_to_pick)

        # Give them an age/gender profile
        age = random.randint(18, 80)
        gender = random.choice(["male", "female"])

        # Figure out ground truth tests/specialists based on our curated mappings
        cluster_id = get_condition_group_for_disease(disease, all_symptoms)
        gt_tests = TEST_MAPPING.get(cluster_id, {}).get("tests", [])
        gt_specialist = SPECIALIST_MAPPING.get(cluster_id, ["General Physician"])

        cases.append({
            "case_id": f"EVAL_{len(cases):04d}",
            "disease_simulated": disease,
            "condition_cluster": cluster_id,
            "age": age,
            "gender": gender,
            "symptoms": ",".join(patient_symptoms),
            "ground_truth_tests": ",".join(gt_tests),
            "ground_truth_specialist": ",".join(gt_specialist),
            "expected_hit": 1 if gt_tests else 0
        })

    eval_df = pd.DataFrame(cases)
    out_path = os.path.join(SYNTHETIC_DIR, "synthetic_cases.csv")
    eval_df.to_csv(out_path, index=False)

    print(f"[INFO] Generated {len(eval_df)} synthetic evaluation cases.")
    print(f"       Saved to: {out_path}")

if __name__ == "__main__":
    run()
