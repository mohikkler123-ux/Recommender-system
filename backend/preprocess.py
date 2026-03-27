"""
preprocess.py — load, clean, merge raw datasets into processed tables.
Handles exact real column formats of Dataset A, B, and C.

Run: python -m backend.preprocess
"""
import os
import pandas as pd
import numpy as np
from backend.mappings import normalize_symptom, CONDITION_CLUSTERS

RAW_DIR    = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")


# ────────────────────────────────────────────────────────────────
# Helpers
# ────────────────────────────────────────────────────────────────
def clean_sym(s: str) -> str:
    """Strip whitespace/underscores and normalize to canonical name."""
    s = str(s).strip().lower().replace("_", " ")
    return normalize_symptom(s)


def symptoms_to_str(lst: list) -> str:
    return ",".join(sorted(set(s for s in lst if s)))


# ────────────────────────────────────────────────────────────────
# Dataset A — itachi9604 chatbot format
# Columns: col0=disease, col1..col17 = symptom names (each cell is a symptom string)
# ────────────────────────────────────────────────────────────────
def load_dataset_a() -> pd.DataFrame:
    path = os.path.join(RAW_DIR, "dataset_a_raw.csv")
    if not os.path.exists(path):
        print(f"[WARN] dataset_a_raw.csv not found. Skipping.")
        return pd.DataFrame()

    df = pd.read_csv(path, header=None)
    df.columns = ["disease"] + [f"s{i}" for i in range(1, len(df.columns))]

    # Drop rows where disease is NaN or looks like a header artifact
    df = df[df["disease"].notna() & (df["disease"].str.strip() != "")].copy()
    df["disease"] = df["disease"].str.strip().str.lower()

    sym_cols = [c for c in df.columns if c != "disease"]
    df["symptoms_normalized"] = df[sym_cols].apply(
        lambda row: symptoms_to_str([clean_sym(v) for v in row if pd.notna(v) and str(v).strip() not in ("", "nan")]),
        axis=1,
    )

    result = df[["disease", "symptoms_normalized"]].dropna()
    print(f"[INFO] Dataset A: {len(result)} rows, {result['disease'].nunique()} unique diseases")
    return result


# ────────────────────────────────────────────────────────────────
# Dataset B — uom190346a patient profile dataset
# Columns: Disease, Fever, Cough, Fatigue, Difficulty Breathing,
#          Age, Gender, Blood Pressure, Cholesterol Level, Outcome Variable
# ────────────────────────────────────────────────────────────────
def load_dataset_b() -> pd.DataFrame:
    path = os.path.join(RAW_DIR, "dataset_b_raw.csv")
    if not os.path.exists(path):
        print(f"[WARN] dataset_b_raw.csv not found. Skipping.")
        return pd.DataFrame()

    df = pd.read_csv(path)
    df.columns = [c.strip().lower() for c in df.columns]
    print(f"[INFO] Dataset B raw: {df.shape}, columns: {list(df.columns)}")

    # Binary symptom columns → symptom list
    binary_sym_cols = ["fever", "cough", "fatigue", "difficulty breathing"]
    present_sym_cols = [c for c in binary_sym_cols if c in df.columns]

    def extract_symptoms(row):
        syms = [col for col in present_sym_cols if str(row.get(col, "No")).strip().lower() == "yes"]
        return symptoms_to_str([normalize_symptom(s) for s in syms])

    df["symptoms_normalized"] = df.apply(extract_symptoms, axis=1)

    # Rename / clean
    rename = {"disease": "disease"}
    df = df.rename(columns=rename)

    if "disease" in df.columns:
        df["disease"] = df["disease"].str.strip().str.lower()
    if "gender" in df.columns:
        df["gender"] = df["gender"].str.strip().str.lower()
    if "age" in df.columns:
        df["age"] = pd.to_numeric(df["age"], errors="coerce")
        df = df[df["age"].between(1, 110)]
    if "blood pressure" in df.columns:
        df.rename(columns={"blood pressure": "blood_pressure"}, inplace=True)
    if "cholesterol level" in df.columns:
        df.rename(columns={"cholesterol level": "cholesterol_level"}, inplace=True)

    keep = [c for c in ["disease", "age", "gender", "blood_pressure", "cholesterol_level", "symptoms_normalized"] if c in df.columns]
    result = df[keep].dropna(subset=["disease"])
    print(f"[INFO] Dataset B processed: {len(result)} rows")
    return result


# ────────────────────────────────────────────────────────────────
# Dataset C — ebrahimelgazar specialist system
# Files used:
#   doctor_versus_disease.csv : Disease, Specialist (no header!)
#   dataset_c_raw.csv (Original_Dataset): Disease, Symptom_1..Symptom_17
# ────────────────────────────────────────────────────────────────
def load_dataset_c_specialist() -> pd.DataFrame:
    path = os.path.join(RAW_DIR, "doctor_versus_disease.csv")
    if not os.path.exists(path):
        print(f"[WARN] doctor_versus_disease.csv not found. Skipping.")
        return pd.DataFrame()

    df = pd.read_csv(path, header=None, names=["disease", "specialist"], encoding="latin1")
    df["disease"]    = df["disease"].str.strip().str.lower()
    df["specialist"] = df["specialist"].str.strip()
    print(f"[INFO] Dataset C specialist map: {len(df)} disease→specialist pairs")
    return df


def load_dataset_c_original() -> pd.DataFrame:
    path = os.path.join(RAW_DIR, "dataset_c_raw.csv")
    if not os.path.exists(path):
        print(f"[WARN] dataset_c_raw.csv not found. Skipping.")
        return pd.DataFrame()

    df = pd.read_csv(path)
    df.columns = [c.strip().lower() for c in df.columns]
    df["disease"] = df["disease"].str.strip().str.lower()

    sym_cols = [c for c in df.columns if c.startswith("symptom_")]
    df["symptoms_normalized"] = df[sym_cols].apply(
        lambda row: symptoms_to_str([clean_sym(v) for v in row if pd.notna(v) and str(v).strip() not in ("", "nan")]),
        axis=1,
    )
    result = df[["disease", "symptoms_normalized"]].dropna()
    print(f"[INFO] Dataset C (original): {len(result)} rows, {result['disease'].nunique()} unique diseases")
    return result


# ────────────────────────────────────────────────────────────────
# Build master symptom vocabulary
# ────────────────────────────────────────────────────────────────
def build_symptom_vocabulary(dfs: list) -> list:
    vocab = set()
    for df in dfs:
        if df is not None and "symptoms_normalized" in df.columns:
            for row in df["symptoms_normalized"]:
                vocab.update([s.strip() for s in str(row).split(",") if s.strip()])
    for cluster in CONDITION_CLUSTERS:
        vocab.update(cluster["symptoms"])
    return sorted(vocab)


# ────────────────────────────────────────────────────────────────
# Main pipeline
# ────────────────────────────────────────────────────────────────
def run():
    os.makedirs(PROCESSED_DIR, exist_ok=True)

    df_a  = load_dataset_a()
    df_b  = load_dataset_b()
    df_c  = load_dataset_c_original()
    df_cs = load_dataset_c_specialist()

    # Save processed files
    for df, name in [(df_a, "dataset_a_processed.csv"),
                     (df_b, "dataset_b_processed.csv"),
                     (df_c, "dataset_c_processed.csv"),
                     (df_cs, "specialist_map.csv")]:
        if df is not None and not df.empty:
            out = os.path.join(PROCESSED_DIR, name)
            df.to_csv(out, index=False)
            print(f"[INFO] Saved {name} ({len(df)} rows)")

    # Build master symptom vocabulary
    vocab = build_symptom_vocabulary([df_a, df_b, df_c])
    vocab_df = pd.DataFrame({"symptom": vocab})
    vocab_df.to_csv(os.path.join(PROCESSED_DIR, "symptom_vocabulary.csv"), index=False)
    print(f"\n[INFO] Symptom vocabulary: {len(vocab)} unique symptoms")

    # Merge A + C as unified disease-symptom corpus
    combined = pd.concat([
        df_a[["disease", "symptoms_normalized"]],
        df_c[["disease", "symptoms_normalized"]] if not df_c.empty else pd.DataFrame()
    ], ignore_index=True).drop_duplicates()
    combined.to_csv(os.path.join(PROCESSED_DIR, "disease_symptom_combined.csv"), index=False)
    print(f"[INFO] Combined disease-symptom corpus: {len(combined)} rows, {combined['disease'].nunique()} diseases")

    print("\n[DONE] Preprocessing complete. Check data/processed/")


if __name__ == "__main__":
    run()
