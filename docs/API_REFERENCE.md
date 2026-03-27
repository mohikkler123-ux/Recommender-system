# API Reference — Healthcare Recommender System

Base URL: `http://127.0.0.1:5001`

---

## Endpoints

### `GET /`

Serves the main web interface.

**Response:** HTML page — the symptom input form.

---

### `POST /recommend`

The core recommendation endpoint. Accepts patient profile and symptom data, returns ranked diagnostic recommendations.

**Request**

```
Content-Type: application/json
```

```json
{
  "age": 45,
  "gender": "male",
  "symptoms": ["chest pain", "breathlessness", "fatigue"],
  "free_text": ""
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `age` | integer | Yes | Patient age in years |
| `gender` | string | Yes | `"male"`, `"female"`, or `"other"` |
| `symptoms` | array of strings | Yes | List of symptoms from the canonical vocabulary |
| `free_text` | string | No | Optional freeform symptom description (parsed by word tokenisation) |

**Response — Success (200)**

```json
{
  "tests": ["ECG", "Chest X-ray", "CBC", "Troponin I", "Lipid Profile"],
  "specialists": ["Cardiologist", "General Physician"],
  "next_step": "Seek emergency or urgent care immediately. Do not delay.",
  "explanation": "Recommendations based on: Cardiac / Cardiovascular (matched: chest pain, breathlessness, fatigue)",
  "top_condition": {
    "id": "CARDIAC",
    "name": "Cardiac / Cardiovascular",
    "severity": "high",
    "score": 0.78,
    "matched_symptoms": ["chest pain", "breathlessness", "fatigue"]
  },
  "all_conditions": [
    {
      "id": "CARDIAC",
      "name": "Cardiac / Cardiovascular",
      "score": 0.78,
      "matched_symptoms": ["chest pain", "breathlessness", "fatigue"]
    },
    {
      "id": "RESPIRATORY",
      "name": "Respiratory",
      "score": 0.32,
      "matched_symptoms": ["breathlessness", "chest pain"]
    }
  ]
}
```

| Field | Type | Description |
|---|---|---|
| `tests` | array of strings | Top recommended diagnostic tests (up to 5), ranked by priority |
| `specialists` | array of strings | Recommended specialist categories (up to 3) |
| `next_step` | string | Urgency / guidance message |
| `explanation` | string | Plain-language explanation of why recommendations were made |
| `top_condition` | object | The highest-scoring matched condition cluster |
| `all_conditions` | array | All top-3 matched conditions with scores and matched symptoms |

**Response — Error (400)**

```json
{ "error": "Please select at least one symptom." }
```

---

### `GET /symptoms`

Returns the complete list of canonical symptoms available for selection in the UI.

**Response (200)**

```json
{
  "symptoms": [
    "abdominal pain",
    "arm pain",
    "back pain",
    "blurred vision",
    "body ache",
    "breathlessness",
    "burning urination",
    "chest pain",
    "chills",
    "constipation",
    "...53 total symptoms..."
  ]
}
```

---

### `GET /health`

Health check endpoint.

**Response (200)**

```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

---

## Scoring Logic (Internal)

Each condition cluster is scored per request using:

```
final_score = symptom_match_score(user_symptoms, cluster_symptoms)
            + severity_boost(severity)
            + profile_boost(age_group, condition_id)
```

| Component | Formula | Range |
|---|---|---|
| `symptom_match_score` | F1 of user ∩ cluster symptom sets | 0.0 – 1.0 |
| `severity_boost` | high=0.10, medium=0.05, low=0.00 | 0.0 – 0.10 |
| `profile_boost` | Age group + condition micro-boost | 0.0 – 0.08 |

---

## Running the Server

```bash
cd /Users/mohikkler/Desktop/Rs\ recommendar\ system/healthcare-recommender
python -m flask --app backend.app run --port 5001
```

Or directly:

```bash
python -m backend.app
```
