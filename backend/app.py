from flask import Flask, request, jsonify
from flask_cors import CORS
from services.extraction import extract_patient_information
from services.clinical_coding import get_clinical_code
from services.triage import determine_priority

app = Flask(__name__)
CORS(app)

@app.get("/")
def home():
    return jsonify({
        "message": "Patient Triage & Clinical Coding API",
        "status": "running"
    })

@app.post("/api/analyze")
def analyze_patient():
    data = request.get_json(silent=True) or {}
    notes = data.get("notes", "").strip()

    if not notes:
        return jsonify({"error": "Patient notes are required"}), 400

    patient_data = extract_patient_information(notes)
    clinical_code = get_clinical_code(patient_data)
    priority, reasons = determine_priority(patient_data)

    return jsonify({
        "patient_data": patient_data,
        "clinical_code": clinical_code,
        "priority": priority,
        "priority_reasons": reasons
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
