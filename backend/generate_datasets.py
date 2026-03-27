"""
generate_datasets.py — generate Dataset B (patient profiles) and Dataset C (specialist mapping)
from Dataset A + curated medical knowledge.

Run: python -m backend.generate_datasets
"""
import os
import random
import pandas as pd
import numpy as np

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

# ─────────────────────────────────────────────────────────────
# Specialist mapping: disease → specialist (curated)
# ─────────────────────────────────────────────────────────────
DISEASE_SPECIALIST_MAP = {
    # Cardiac
    "heart attack": "Cardiologist",
    "hypertension": "Cardiologist",
    "heart failure": "Cardiologist",
    "coronary artery disease": "Cardiologist",
    "arrhythmia": "Cardiologist",
    # Respiratory
    "pneumonia": "Pulmonologist",
    "tuberculosis": "Pulmonologist",
    "bronchial asthma": "Pulmonologist",
    "chronic lung disease": "Pulmonologist",
    "common cold": "General Physician",
    "influenza": "General Physician",
    # Neurological
    "migraine": "Neurologist",
    "paralysis (brain hemorrhage)": "Neurologist",
    "cervical spondylosis": "Neurologist",
    "epilepsy": "Neurologist",
    "vertigo": "Neurologist",
    # Gastrointestinal
    "gastroenteritis": "Gastroenterologist",
    "peptic ulcer disease": "Gastroenterologist",
    "gerd": "Gastroenterologist",
    "jaundice": "Gastroenterologist",
    "hepatitis a": "Gastroenterologist",
    "hepatitis b": "Gastroenterologist",
    "hepatitis c": "Gastroenterologist",
    "hepatitis d": "Gastroenterologist",
    "hepatitis e": "Gastroenterologist",
    "alcoholic hepatitis": "Gastroenterologist",
    "cirrhosis of the liver": "Gastroenterologist",
    # Endocrine
    "diabetes": "Endocrinologist",
    "hypoglycemia": "Endocrinologist",
    "hypothyroidism": "Endocrinologist",
    "hyperthyroidism": "Endocrinologist",
    # Musculoskeletal
    "osteoarthritis": "Orthopedic Surgeon",
    "arthritis": "Rheumatologist",
    "back pain": "Orthopedic Surgeon",
    "dimorphic hemmorhoids(piles)": "Gastroenterologist",
    "varicose veins": "Vascular Surgeon",
    # Dermatological
    "fungal infection": "Dermatologist",
    "acne": "Dermatologist",
    "psoriasis": "Dermatologist",
    "impetigo": "Dermatologist",
    "chicken pox": "General Physician",
    # Urological
    "urinary tract infection": "Urologist",
    "chronic kidney disease": "Nephrologist",
    "kidney stones": "Urologist",
    # ENT
    "allergy": "ENT Specialist",
    "sinusitis": "ENT Specialist",
    # Infection
    "malaria": "General Physician",
    "dengue": "General Physician",
    "typhoid": "General Physician",
    "aids": "Infectious Disease Specialist",
    "covid-19": "General Physician",
}

DEFAULT_SPECIALIST = "General Physician"

# Age distribution by disease (rough real-world priors)
AGE_RANGES = {
    "heart attack": (40, 80),
    "hypertension": (35, 75),
    "diabetes": (30, 70),
    "arthritis": (45, 80),
    "osteoarthritis": (50, 80),
    "migraine": (18, 50),
    "chicken pox": (5, 30),
    "acne": (12, 30),
    "common cold": (5, 70),
    "influenza": (5, 70),
}
DEFAULT_AGE_RANGE = (18, 70)

GENDERS = ["male", "female"]


def generate_dataset_b_from_a():
    """Generate patient profile dataset derived from Dataset A."""
    path_a = os.path.join(RAW_DIR, "dataset_a_raw.csv")
    if not os.path.exists(path_a):
        print("[WARN] dataset_a_raw.csv not found. Cannot derive Dataset B.")
        return

    df_a = pd.read_csv(path_a, header=None)
    # First row is empty header; col 0 = disease, cols 1+ = symptoms
    # Rename columns
    df_a.columns = ["disease"] + [f"symptom_{i}" for i in range(1, len(df_a.columns))]

    # Drop header artifact row if any
    df_a = df_a[df_a["disease"] != "disease"].copy()
    df_a["disease"] = df_a["disease"].str.strip().str.lower()

    random.seed(42)
    np.random.seed(42)

    rows = []
    for _, row in df_a.iterrows():
        disease = row["disease"]
        symptoms = [str(v).strip() for v in row[1:] if pd.notna(v) and str(v).strip() and str(v).strip() != "nan"]

        if not symptoms:
            continue

        age_range = AGE_RANGES.get(disease, DEFAULT_AGE_RANGE)
        age = random.randint(*age_range)
        gender = random.choice(GENDERS)
        specialist = DISEASE_SPECIALIST_MAP.get(disease, DEFAULT_SPECIALIST)
        symptom_str = ",".join(symptoms[:6])  # use up to 6 symptoms

        rows.append({
            "patient_id": f"P{len(rows):05d}",
            "age": age,
            "gender": gender,
            "symptoms": symptom_str,
            "disease": disease,
            "specialist": specialist,
        })

    df_b = pd.DataFrame(rows)
    df_b.to_csv(os.path.join(RAW_DIR, "dataset_b_raw.csv"), index=False)
    print(f"[INFO] Dataset B created: {len(df_b)} rows")
    return df_b


def generate_dataset_c():
    """Generate specialist-disease mapping dataset."""
    rows = []
    for disease, specialist in DISEASE_SPECIALIST_MAP.items():
        rows.append({
            "disease": disease,
            "specialist": specialist,
        })

    df_c = pd.DataFrame(rows)
    df_c.to_csv(os.path.join(RAW_DIR, "dataset_c_raw.csv"), index=False)
    print(f"[INFO] Dataset C created: {len(df_c)} entries")
    return df_c


def run():
    os.makedirs(RAW_DIR, exist_ok=True)
    print("[INFO] Generating Dataset B (patient profiles)...")
    df_b = generate_dataset_b_from_a()

    print("[INFO] Generating Dataset C (specialist mapping)...")
    df_c = generate_dataset_c()

    print("\n[DONE] Dataset generation complete.")
    if df_b is not None:
        print(f"       dataset_b_raw.csv: {len(df_b)} rows")
    print(f"       dataset_c_raw.csv: {len(df_c)} rows")


if __name__ == "__main__":
    run()
