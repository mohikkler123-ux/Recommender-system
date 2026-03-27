import os
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
from backend.recommender import generate_recommendations
from backend.ranker import rank_recommendations

# Get absolute paths to ensure Flask can serve templates and static files without path traversal issues
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
TEMPLATE_DIR = os.path.join(FRONTEND_DIR, "templates")
STATIC_DIR = os.path.join(FRONTEND_DIR, "static")

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
CORS(app, resources={r"/*": {"origins": "*"}})

# Load all available symptoms for the multiselect
from backend.mappings import CONDITION_CLUSTERS

ALL_SYMPTOMS = sorted(set(
    symptom
    for cluster in CONDITION_CLUSTERS
    for symptom in cluster["symptoms"]
))

@app.route("/")
def index():
    return render_template("index.html", symptoms=ALL_SYMPTOMS)

@app.route("/recommend", methods=["POST", "OPTIONS"])
def recommend():
    if request.method == "OPTIONS":
        return jsonify({}), 200
        
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON payload provided"}), 400
        
    symptoms = data.get("symptoms", [])
    age = int(data.get("age", 30))
    gender = data.get("gender", "unknown")
    free_text = data.get("free_text", "")

    # Ensure symptoms is always a list
    if isinstance(symptoms, str):
        symptoms = [symptoms]
    elif not isinstance(symptoms, list):
        symptoms = list(symptoms)

    # Parse free_text symptoms if provided
    if free_text:
        extra = [s.strip() for s in free_text.replace(",", " ").split() if len(s.strip()) > 3]
        symptoms.extend(extra)

    if not symptoms:
        return jsonify({"error": "Please select at least one symptom."}), 400

    raw_results = generate_recommendations(symptoms, age=age, gender=gender)
    final_output = rank_recommendations(raw_results)

    return jsonify(final_output)

@app.route("/symptoms", methods=["GET"])
def get_symptoms():
    return jsonify({"symptoms": ALL_SYMPTOMS})

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "version": "1.0.0"})

# Explicitly serve favicons to stop 404s
@app.route("/favicon.ico")
def favicon():
    return "", 204

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
