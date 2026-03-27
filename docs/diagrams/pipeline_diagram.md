# Dataset Pipeline Diagram

```mermaid
flowchart LR
    subgraph RAW ["📂 Raw Data (data/raw/)"]
        A1[dataset_a_raw.csv\nSymptom–Disease\n~4800 rows]
        A2[dataset_b_raw.csv\nPatient Profiles\n~300 rows]
        A3[dataset_c_raw.csv\nDoctor–Disease\n~4800 rows]
        A4[doctor_versus_disease.csv\nSpecialist Labels]
        A5[symptom_weights.csv\nSeverity Weights]
    end

    subgraph PROC ["⚙️ preprocess.py"]
        B1[Normalize column names]
        B2[Standardize symptom labels\nvia SYMPTOM_ALIASES]
        B3[Map specialist categories\nto standard names]
        B4[Handle missing values]
        B5[Build master symptom\nvocabulary]
    end

    subgraph OUT ["📂 Processed Data (data/processed/)"]
        C1[dataset_a_processed.csv]
        C2[dataset_b_processed.csv]
        C3[dataset_c_processed.csv]
        C4[disease_symptom_combined.csv]
        C5[specialist_map.csv]
        C6[symptom_vocabulary.csv]
    end

    subgraph CUR ["🗂️ Curated Layer (mappings.py)"]
        D1[CONDITION_CLUSTERS\n10 condition groups]
        D2[TEST_MAPPING\nCondition → Tests]
        D3[SPECIALIST_MAPPING\nCondition → Specialist]
        D4[NEXT_STEP_MAPPING\nCondition + Severity → Guidance]
    end

    RAW --> PROC --> OUT
    OUT --> CUR
    CUR --> E[Recommender Engine]

    style RAW fill:#E3F2FD
    style PROC fill:#FFF3E0
    style OUT fill:#E8F5E9
    style CUR fill:#F3E5F5
```
