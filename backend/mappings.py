"""
mappings.py — centralized curated mapping tables
All condition → tests / specialist / next-step / explanation mappings live here.
"""

# Master symptom alias dictionary: normalize user input to canonical names
SYMPTOM_ALIASES = {
    "high fever": "fever",
    "stomach pain": "abdominal pain",
    "belly pain": "abdominal pain",
    "shortness of breath": "breathlessness",
    "breathing difficulty": "breathlessness",
    "short of breath": "breathlessness",
    "chest tightness": "chest pain",
    "back ache": "back pain",
    "back-ache": "back pain",
    "headache": "headache",
    "head ache": "headache",
    "throwing up": "vomiting",
    "joint ache": "joint pain",
    "loose motion": "diarrhea",
    "loose stools": "diarrhea",
    "running nose": "runny nose",
}

# Condition cluster definitions: each cluster has symptoms and weights
CONDITION_CLUSTERS = [
    {
        "id": "CARDIAC",
        "name": "Cardiac / Cardiovascular",
        "symptoms": ["chest pain", "breathlessness", "fatigue", "palpitations", "sweating", "arm pain"],
        "severity": "high",
    },
    {
        "id": "RESPIRATORY",
        "name": "Respiratory",
        "symptoms": ["cough", "breathlessness", "fever", "chest pain", "wheezing", "sputum"],
        "severity": "medium",
    },
    {
        "id": "NEUROLOGICAL",
        "name": "Neurological",
        "symptoms": ["headache", "dizziness", "vision changes", "numbness", "weakness", "seizures"],
        "severity": "high",
    },
    {
        "id": "GASTROINTESTINAL",
        "name": "Gastrointestinal",
        "symptoms": ["abdominal pain", "vomiting", "nausea", "diarrhea", "constipation", "bloating", "heartburn"],
        "severity": "medium",
    },
    {
        "id": "INFECTION",
        "name": "Infection / Fever Illness",
        "symptoms": ["fever", "chills", "fatigue", "body ache", "sweating", "loss of appetite"],
        "severity": "medium",
    },
    {
        "id": "MUSCULOSKELETAL",
        "name": "Musculoskeletal",
        "symptoms": ["joint pain", "back pain", "muscle pain", "swelling", "stiffness", "weakness"],
        "severity": "low",
    },
    {
        "id": "DERMATOLOGICAL",
        "name": "Dermatological",
        "symptoms": ["rash", "itching", "skin lesion", "redness", "swelling"],
        "severity": "low",
    },
    {
        "id": "UROLOGICAL",
        "name": "Urological",
        "symptoms": ["burning urination", "frequent urination", "blood in urine", "lower back pain", "pelvic pain"],
        "severity": "medium",
    },
    {
        "id": "ENDOCRINE",
        "name": "Endocrine / Metabolic",
        "symptoms": ["excessive thirst", "frequent urination", "fatigue", "weight loss", "blurred vision"],
        "severity": "medium",
    },
    {
        "id": "ENT",
        "name": "ENT (Ear Nose Throat)",
        "symptoms": ["sore throat", "runny nose", "ear pain", "nasal congestion", "sneezing", "hoarseness"],
        "severity": "low",
    },
]

# Curated mapping: condition_id → recommended tests
TEST_MAPPING = {
    "CARDIAC": {
        "tests": ["ECG", "Chest X-ray", "CBC", "Troponin I", "Lipid Profile", "Echocardiogram"],
        "explanation": "Cardiac symptoms such as chest pain and breathlessness require cardiovascular screening.",
    },
    "RESPIRATORY": {
        "tests": ["Chest X-ray", "Pulmonary Function Test", "CBC", "Sputum Culture", "Pulse Oximetry"],
        "explanation": "Respiratory symptoms indicate possible lung or airway involvement, requiring lung function assessment.",
    },
    "NEUROLOGICAL": {
        "tests": ["MRI Brain", "CT Scan Head", "Blood Pressure Check", "Blood Sugar", "EEG"],
        "explanation": "Neurological symptoms require imaging and baseline metabolic checks.",
    },
    "GASTROINTESTINAL": {
        "tests": ["CBC", "Ultrasound Abdomen", "Liver Function Test", "Stool Culture", "H. pylori Test"],
        "explanation": "Gastrointestinal symptoms suggest abdominal organ involvement.",
    },
    "INFECTION": {
        "tests": ["CBC", "CRP", "Blood Culture", "Malaria Test", "Dengue NS1", "Widal Test"],
        "explanation": "Fever and systemic symptoms suggest possible infection requiring pathogen identification.",
    },
    "MUSCULOSKELETAL": {
        "tests": ["X-ray Affected Joint", "CBC", "ESR", "CRP", "Uric Acid", "Calcium Level"],
        "explanation": "Joint and muscle symptoms require structural and inflammatory marker assessment.",
    },
    "DERMATOLOGICAL": {
        "tests": ["Skin Scraping KOH", "CBC", "IgE Levels", "Patch Test", "Skin Biopsy (if needed)"],
        "explanation": "Skin symptoms may indicate infection, allergy, or inflammatory conditions.",
    },
    "UROLOGICAL": {
        "tests": ["Urine Routine Microscopy", "Urine Culture", "CBC", "Renal Function Test", "Ultrasound KUB"],
        "explanation": "Urinary symptoms require kidney and urinary tract evaluation.",
    },
    "ENDOCRINE": {
        "tests": ["Fasting Blood Sugar", "HbA1c", "Thyroid Function Test", "Lipid Profile", "Urine Microalbumin"],
        "explanation": "Metabolic symptoms suggest possible hormonal or glucose regulation disorder.",
    },
    "ENT": {
        "tests": ["Throat Swab Culture", "CBC", "Nasal Smear", "Allergy Panel", "Hearing Test"],
        "explanation": "ENT symptoms may indicate infection, allergy, or structural issues in ear-nose-throat region.",
    },
}

# Curated mapping: condition_id → specialist
SPECIALIST_MAPPING = {
    "CARDIAC": ["Cardiologist", "General Physician"],
    "RESPIRATORY": ["Pulmonologist", "General Physician"],
    "NEUROLOGICAL": ["Neurologist", "General Physician"],
    "GASTROINTESTINAL": ["Gastroenterologist", "General Physician"],
    "INFECTION": ["General Physician", "Infectious Disease Specialist"],
    "MUSCULOSKELETAL": ["Orthopedic Surgeon", "Rheumatologist"],
    "DERMATOLOGICAL": ["Dermatologist", "General Physician"],
    "UROLOGICAL": ["Urologist", "Nephrologist"],
    "ENDOCRINE": ["Endocrinologist", "General Physician"],
    "ENT": ["ENT Specialist", "General Physician"],
}

# Curated mapping: condition_id + severity → next step
NEXT_STEP_MAPPING = {
    ("CARDIAC", "high"): "Seek emergency or urgent care immediately. Do not delay.",
    ("CARDIAC", "medium"): "Consult a Cardiologist within 24-48 hours.",
    ("RESPIRATORY", "high"): "Urgent respiratory assessment recommended.",
    ("RESPIRATORY", "medium"): "Consult Pulmonologist or General Physician within a few days.",
    ("NEUROLOGICAL", "high"): "Seek immediate neurological evaluation. Do not drive.",
    ("NEUROLOGICAL", "medium"): "Book a neurology consultation within 48 hours.",
    ("GASTROINTESTINAL", "high"): "Consider emergency visit if pain is severe or persistent.",
    ("GASTROINTESTINAL", "medium"): "Consult Gastroenterologist within 3-5 days.",
    ("INFECTION", "high"): "Seek immediate care if fever is very high or breathing is affected.",
    ("INFECTION", "medium"): "Consult General Physician within 1-2 days.",
    ("MUSCULOSKELETAL", "low"): "Book Orthopedic consultation; rest and avoid strain.",
    ("MUSCULOSKELETAL", "medium"): "Consult Rheumatologist or Orthopedic within a week.",
    ("DERMATOLOGICAL", "low"): "Consult Dermatologist at your convenience.",
    ("DERMATOLOGICAL", "medium"): "Consult Dermatologist within a few days.",
    ("UROLOGICAL", "medium"): "Consult Urologist or General Physician within 2-3 days.",
    ("UROLOGICAL", "high"): "Seek urgent care if blood in urine or severe pain.",
    ("ENDOCRINE", "medium"): "Book Endocrinologist appointment for comprehensive metabolic evaluation.",
    ("ENT", "low"): "Consult ENT Specialist or General Physician.",
    ("ENT", "medium"): "Consult ENT Specialist within a few days.",
}

def get_next_step(condition_id: str, severity: str) -> str:
    key = (condition_id, severity)
    return NEXT_STEP_MAPPING.get(key, "Please consult a General Physician for evaluation.")

def normalize_symptom(symptom: str) -> str:
    """Map symptom alias to canonical name."""
    return SYMPTOM_ALIASES.get(symptom.strip().lower(), symptom.strip().lower())
