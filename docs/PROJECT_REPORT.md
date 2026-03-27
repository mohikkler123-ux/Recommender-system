# Healthcare Recommendation System for Diagnostic Test and Specialist Suggestion
## Based on Patient Symptoms and Basic Profile Data

---

## Abstract

This project presents a **web-based healthcare recommender system** that provides personalised diagnostic test recommendations, specialist referrals, and urgency guidance based on patient-supplied symptom and profile data. The system employs a hybrid approach combining curated expert-inspired condition mappings with a weighted content-based scoring model. Input features include age, gender, and a multi-select symptom list. The output consists of ranked diagnostic tests, specialist categories, and a next-step guidance message — each accompanied by an explanation. The system is evaluated against 200 synthetic patient cases using standard recommender-system metrics: **Precision@3 = 0.59, Recall@3 = 0.33, F1@3 = 0.43, MAP = 0.52**. A Flask-based web interface makes the system accessible and interactive.

> **Keywords:** healthcare recommender system, symptom-based recommendation, diagnostic test suggestion, content-based filtering, explainable AI, medical decision support

---

## 1. Introduction

Healthcare decision-making is a complex process requiring assessment of symptoms, patient profile, and medical history. In low-resource or high-demand settings, patients often face delays in determining which diagnostic tests to take or which specialist to consult. Early, guided decision support — even at a preliminary level — can improve outcomes by directing patients toward appropriate care faster.

This project addresses the lack of lightweight, explainable, symptom-driven recommendation tools by building a domain-specific **healthcare recommender system**. Unlike disease-prediction approaches, this system focuses on the recommendation task: given symptoms and a patient profile, **recommend the most relevant diagnostic tests, specialist category, and urgency guidance**.

### 1.1 Research Gap

Existing tools in this domain either:
- Focus solely on disease *prediction* (classification), not on *actionable recommendations*
- Require laboratory data or EHRs not available to the general public
- Lack explainability — providing outputs without reasoning
- Are too complex for lightweight web deployment

This project fills the gap by building a **transparent, lightweight, rule-guided recommender** grounded in public datasets and expert-curated medical mappings.

---

## 2. Objectives

1. Build a symptom-driven recommendation engine that returns diagnostic tests, specialist categories, and next-step guidance.
2. Combine multiple public healthcare datasets into a unified, normalised internal schema.
3. Develop a curated condition-cluster mapping layer linking symptoms to tests and specialists.
4. Implement a weighted hybrid scoring model integrating symptom match, severity, and patient profile.
5. Evaluate the system on synthetic patient cases using Precision@K, Recall@K, F1@K, and MAP.
6. Deploy the system as an accessible Flask web application with a user-friendly interface and explainability output.

---

## 3. System Architecture

The system follows a six-stage pipeline:

```
Input → Preprocessing → Condition Scoring → Ranking → Explanation → Output
```

| Stage | Module | Description |
|---|---|---|
| Input Collection | `app.py` + `index.html` | Web form captures age, gender, symptoms, optional free-text |
| Preprocessing | `preprocess.py`, `utils.py` | Symptom normalisation, alias mapping, age-group classification |
| Condition Scoring | `recommender.py` | Scores each condition cluster against user symptoms |
| Ranking | `ranker.py` | Aggregates and ranks tests/specialists across top-K conditions |
| Explanation | `ranker.py` | Builds natural-language explanation from matched symptoms |
| Output | `app.py` → `index.html` | JSON response rendered into structured result cards |

See [architecture_diagram.md](diagrams/architecture_diagram.md) for the full system diagram.

---

## 4. Dataset Strategy

Due to the absence of a single public dataset directly linking symptoms to recommended diagnostic tests, a **hybrid dataset strategy** was adopted.

### 4.1 Datasets Used

| Dataset | Purpose | Size |
|---|---|---|
| Dataset A — Symptom–Disease | Primary symptom backbone; maps symptoms to disease labels | ~4,800 rows |
| Dataset B — Patient Profiles | Adds age, gender, health indicator context | ~300 rows |
| Dataset C — Doctor–Disease | Specialist category linkage | ~4,800 rows |
| `doctor_versus_disease.csv` | Specialist label normalisation | ~40 rows |
| `symptom_weights.csv` | Symptom severity weights | ~130 rows |

### 4.2 Preprocessing Steps

1. Column name normalisation across all sources
2. Symptom label standardisation via `SYMPTOM_ALIASES` dictionary (24 alias mappings)
3. Specialist category mapping to 10 canonical categories (GP, Cardiologist, Neurologist, etc.)
4. Missing value handling
5. Master symptom vocabulary creation (`symptom_vocabulary.csv` — 132 unique terms)

### 4.3 Curated Mapping Layer

Because no public dataset cleanly provides symptom → diagnostic test mappings, a **curated expert-inspired mapping layer** was created in `mappings.py`:

- **10 condition clusters** (CARDIAC, RESPIRATORY, NEUROLOGICAL, GASTROINTESTINAL, INFECTION, MUSCULOSKELETAL, DERMATOLOGICAL, UROLOGICAL, ENDOCRINE, ENT)
- Each cluster defines: symptom list, severity level, recommended tests, specialist, and next-step guidance
- This forms the recommendation knowledge base of the system

See [pipeline_diagram.md](diagrams/pipeline_diagram.md) for the data flow.

---

## 5. Methodology

### 5.1 Recommendation Approach

The system uses a **hybrid rule-based + content-based scoring** approach. No deep learning is used; this keeps the system interpretable, fast, and viva-friendly.

#### Stage 1 — Symptom Normalisation

User input symptoms are lowercased, stripped, deduplicated, and mapped through `SYMPTOM_ALIASES`:
```
"shortness of breath" → "breathlessness"
"stomach pain" → "abdominal pain"
```

Age is mapped to an age group:
- `< 13` → `pediatric`
- `13–25` → `young_adult`
- `26–50` → `middle_aged`
- `> 50` → `senior`

#### Stage 2 — Condition Cluster Scoring

For each of the 10 condition clusters, a final score is computed:

```
final_score = symptom_match_score + severity_boost + profile_boost
```

Where:
- **`symptom_match_score`** = F1 of the overlap between user symptoms and cluster symptoms:
  ```
  precision = |user ∩ cluster| / |cluster|
  recall    = |user ∩ cluster| / |user|
  F1        = 2 * precision * recall / (precision + recall)
  ```
- **`severity_boost`**: high = 0.10, medium = 0.05, low = 0.00
- **`profile_boost`**: domain-knowledge micro-boosts (e.g. senior + CARDIAC +0.08)

Clusters with `symptom_match_score == 0` are excluded outright.

#### Stage 3 — Ranking

The top-3 scoring conditions are taken. Tests are aggregated across these conditions using **inverse-rank weighting**:
```
weight = 1 / (rank + 1)
test_score += weight × (1 / (position_in_condition + 1))
```
Tests are then sorted by this aggregated score and the top-5 are returned.

Specialists are deduplicated and listed in score order. The next-step message is taken from the highest-scoring condition.

### 5.2 Explainability

Every output includes:
- Which condition clusters matched
- Which user symptoms triggered each match
- A natural-language next-step message

Example output explanation:
```
Recommendations based on: Cardiac / Cardiovascular (matched: chest pain, breathlessness, fatigue)
| Infection / Fever Illness (matched: fatigue)
```

See [recommendation_flowchart.md](diagrams/recommendation_flowchart.md) for the full decision process.

---

## 6. Evaluation

### 6.1 Evaluation Dataset

200 synthetic patient cases were generated using `generate_eval_data.py`, each containing:
- Patient profile (age, gender)
- Symptom list
- Ground-truth diagnostic tests (derived from the curated mappings per condition)

### 6.2 Metrics Used

| Metric | Definition |
|---|---|
| **Precision@K** | Of the top-K recommendations, what fraction are relevant? |
| **Recall@K** | Of all relevant items, what fraction appear in the top-K? |
| **F1@K** | Harmonic mean of Precision@K and Recall@K |
| **MAP** | Mean Average Precision — position-weighted precision across all cases |

### 6.3 Results

| Metric | Value |
|---|---|
| **Precision@3** | **0.5917** |
| **Recall@3** | 0.3338 |
| **F1@3** | 0.4261 |
| **MAP** | **0.5235** |
| Total Cases | 200 |

### 6.4 Discussion

- **Precision@3 of 0.59** indicates that over half of the top-3 recommended tests are clinically relevant for any given symptom set — a strong result for a lightweight rule-based system without machine learning.
- **Recall@3 of 0.33** is moderate. Since ground-truth may contain 4–6 clinically required tests but only 3 are recommended, some recall loss is inherent to the K=3 cutoff. Increasing to K=5 would improve this.
- **MAP of 0.52** confirms that relevant items tend to appear near the top of the ranked list, demonstrating that ranking order is meaningful.

See [EVALUATION_REPORT.md](EVALUATION_REPORT.md) for the full metric breakdown and [evaluation_pipeline.md](diagrams/evaluation_pipeline.md) for the evaluation pipeline.

---

## 7. Web Interface

The web application is built using **Flask (Python)** for the backend and **HTML/CSS/JavaScript** for the frontend.

### 7.1 Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask, flask-cors |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Data | CSV files (pandas) |
| Evaluation | Custom Python metrics (no sklearn) |

### 7.2 Key API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Serves the web UI |
| `/recommend` | POST | Accepts JSON input, returns recommendations |
| `/symptoms` | GET | Returns full symptom list |
| `/health` | GET | System health check |

### 7.3 Input / Output

**Input (web form):**
- Age (numeric)
- Gender (Male / Female / Other)
- Symptoms (multi-select from 53 canonical symptoms)
- Optional free-text symptoms

**Output (result cards):**
- Top recommended diagnostic tests (up to 5)
- Specialist categories (up to 3)
- Urgency / next-step guidance
- Explanation of why each was recommended

---

## 8. File Structure

```
healthcare-recommender/
│
├── data/
│   ├── raw/          ← Original unmodified datasets
│   ├── processed/    ← Cleaned, normalised datasets
│   └── synthetic/    ← Evaluation cases + results
│
├── notebooks/
│   └── exploration.ipynb     ← Dataset analysis notebook
│
├── backend/
│   ├── app.py        ← Flask web app + API routes
│   ├── preprocess.py ← Data cleaning pipeline
│   ├── recommender.py← Condition scoring engine
│   ├── ranker.py     ← Recommendation ranking
│   ├── evaluator.py  ← Precision/Recall/F1/MAP metrics
│   ├── mappings.py   ← All curated condition mappings
│   └── utils.py      ← Helper functions
│
├── frontend/
│   ├── templates/index.html ← Web UI
│   └── static/
│       ├── style.css
│       └── app.js
│
├── docs/
│   ├── PROJECT_REPORT.md     ← This document
│   ├── API_REFERENCE.md
│   ├── EVALUATION_REPORT.md
│   ├── VIVA_PREP.md
│   ├── diagrams/
│   └── screenshots/
│
├── requirements.txt
└── README.md
```

---

## 9. Limitations

1. **Rule-based knowledge base**: The 10 condition clusters are manually curated. Rare or unusual symptom combinations may not match any cluster.
2. **No patient history memory**: Each query is stateless — prior visits or medication history are not used.
3. **Recall constraint at K=3**: Increasing K or refining scoring weights would improve recall.
4. **Synthetic evaluation data**: Ground-truth is derived from the same mapping layer used for inference, which limits the independence of the evaluation. Real clinical data would provide stronger validation.

---

## 10. Conclusion and Future Work

This project successfully demonstrates a **lightweight, explainable, web-deployable healthcare recommender system** built without deep learning. The system achieves meaningful Precision@3 (0.59) and MAP (0.52) on 200 synthetic test cases. It covers the full recommender-system pipeline: data fusion, content-based scoring, ranking, evaluation, explainability, and web deployment.

### Potential Future Enhancements

| Feature | Description |
|---|---|
| Free-text NLP | Parse user typed descriptions using NLP/keyword extraction |
| Vector similarity | Use FAISS to find symptom similarity beyond exact matches |
| LLM explanations | Generate natural-language explanation using a language model |
| Patient history | Personalise recommendations using previous consultation data |
| PDF report | Export recommendations as a printable patient report |
| Database backend | Replace CSV storage with PostgreSQL for scale |
| A/B testing | Compare rule-based vs. ML-based scoring on real clinical data |

---

*Document prepared for academic project submission.*  
*System version: 1.0.0 — March 2026*
