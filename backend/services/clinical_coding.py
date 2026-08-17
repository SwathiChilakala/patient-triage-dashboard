import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "icd_codes.json"

def load_codes():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)

def get_clinical_code(patient):
    codes = load_codes()

    for symptom in patient.get("symptoms", []):
        if symptom in codes:
            return codes[symptom]

    return {
        "code": "PENDING",
        "description": "No configured code mapping"
    }
