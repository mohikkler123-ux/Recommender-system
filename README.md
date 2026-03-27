# Healthcare Recommender System

> A web-based system that recommends diagnostic tests, specialist categories, and urgency guidance based on patient symptoms and profile data.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![Flask](https://img.shields.io/badge/Framework-Flask-black)](https://flask.palletsprojects.com)
[![Evaluation](https://img.shields.io/badge/Precision%40K-0.59-green)]()
[![MAP](https://img.shields.io/badge/MAP-0.52-green)]()

---

## What It Does

Given a patient's **age**, **gender**, and **selected symptoms**, the system returns:

- ✅ Top **diagnostic tests** to take (ranked)
- ✅ **Specialist category** to consult
- ✅ **Urgency / next-step** guidance
- ✅ **Explanation** of why each recommendation was made

---

## Evaluation Results

| Metric | Score |
|---|---|
| Precision@3 | **0.5917** |
| Recall@3 | 0.3338 |
| F1@3 | 0.4261 |
| MAP | **0.5235** |
| Evaluation cases | 200 |

---

## How to Run

### 1. Set up environment

```bash
cd "/Users/mohikkler/Desktop/Rs recommendar system"
python -m venv .venv
source .venv/bin/activate
pip install -r healthcare-recommender/requirements.txt
```

### 2. Start the Flask server

```bash
cd healthcare-recommender
python -m backend.app
```

Open your browser at: **http://127.0.0.1:5001**

### 3. Run Evaluation

```bash
cd healthcare-recommender
python -m backend.evaluator
```

Results are saved to `data/synthetic/evaluation_results.json`.

---

## Folder Structure

```
healthcare-recommender/
│
├── data/
│   ├── raw/                  ← Original datasets (unmodified)
│   ├── processed/            ← Cleaned, normalised data
│   └── synthetic/            ← Evaluation cases + results
│
├── notebooks/
│   └── exploration.ipynb     ← Dataset analysis
│
├── backend/
│   ├── app.py                ← Flask API (4 endpoints)
│   ├── preprocess.py         ← Data cleaning pipeline
│   ├── recommender.py        ← Condition scoring engine
│   ├── ranker.py             ← Recommendation ranking
│   ├── evaluator.py          ← Metrics: Precision/Recall/F1/MAP
│   ├── mappings.py           ← Curated condition → test/specialist mappings
│   └── utils.py              ← Helper utilities
│
├── frontend/
│   ├── templates/index.html  ← Web UI
│   └── static/               ← CSS + JS
│
├── docs/
│   ├── PROJECT_REPORT.md     ← Full academic report
│   ├── API_REFERENCE.md      ← Endpoint documentation
│   ├── EVALUATION_REPORT.md  ← Metrics breakdown
│   ├── VIVA_PREP.md          ← Q&A preparation
│   ├── diagrams/             ← Architecture & pipeline diagrams
│   └── screenshots/          ← UI screenshots
│
├── requirements.txt
└── README.md
```

---

## API Quick Reference

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Serves web UI |
| `/recommend` | POST | Returns recommendations (JSON) |
| `/symptoms` | GET | Returns all available symptoms |
| `/health` | GET | Health check |

See [docs/API_REFERENCE.md](docs/API_REFERENCE.md) for full schema and examples.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask, flask-cors |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Data | CSV (pandas) |
| ML/Scoring | Custom rule-based + content-based scoring |
| Evaluation | Custom Precision@K, Recall@K, F1, MAP (no external ML library) |

---

## Documentation

| Document | Description |
|---|---|
| [PROJECT_REPORT.md](docs/PROJECT_REPORT.md) | Full academic-style project report |
| [API_REFERENCE.md](docs/API_REFERENCE.md) | Flask API documentation |
| [EVALUATION_REPORT.md](docs/EVALUATION_REPORT.md) | Metrics analysis |
| [VIVA_PREP.md](docs/VIVA_PREP.md) | Viva Q&A preparation (20 questions) |
| [architecture_diagram.md](docs/diagrams/architecture_diagram.md) | System architecture |
| [pipeline_diagram.md](docs/diagrams/pipeline_diagram.md) | Dataset pipeline |
| [recommendation_flowchart.md](docs/diagrams/recommendation_flowchart.md) | Recommendation logic |
| [evaluation_pipeline.md](docs/diagrams/evaluation_pipeline.md) | Evaluation pipeline |

---

## Disclaimer

This system is a **preliminary decision-support tool** intended for academic and educational use only. It is **not a medical diagnosis device**. Always consult a qualified healthcare professional before making medical decisions.
