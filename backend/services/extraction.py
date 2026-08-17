import json
import os
import re

OpenAI = None

try:
    from openai import OpenAI as OpenAIClient
    OpenAI = OpenAIClient
except Exception:
    OpenAI = None

# The LLM converts natural patient language into this controlled vocabulary.
STANDARD_SYMPTOMS = [
    "chest pain",
    "difficulty breathing",
    "shortness of breath",
    "dizziness",
    "fainting",
    "unconsciousness",
    "severe bleeding",
    "bleeding",
    "fever",
    "headache",
    "vomiting",
    "nausea",
    "abdominal pain",
    "cough",
    "weakness",
    "confusion",
    "seizure",
    "rash",
    "back pain",
    "neck pain",
    "sore throat",
    "diarrhea",
    "constipation",
    "swelling",
    "palpitations",
    "blurred vision",
    "painful urination"
]

SCHEMA = {
    "type": "object",
    "properties": {
        "symptoms": {
            "type": "array",
            "items": {"type": "string", "enum": STANDARD_SYMPTOMS}
        },
        "severity": {
            "type": "string",
            "enum": ["mild", "moderate", "severe", "unknown"]
        },
        "duration": {"type": "string"},
        "existing_conditions": {
            "type": "array",
            "items": {"type": "string"}
        },
        "vital_signs": {
            "type": "object",
            "properties": {
                "temperature": {"type": "string"},
                "heart_rate": {"type": "string"},
                "blood_pressure": {"type": "string"},
                "oxygen_saturation": {"type": "string"}
            },
            "required": [
                "temperature",
                "heart_rate",
                "blood_pressure",
                "oxygen_saturation"
            ],
            "additionalProperties": False
        }
    },
    "required": [
        "symptoms",
        "severity",
        "duration",
        "existing_conditions",
        "vital_signs"
    ],
    "additionalProperties": False
}

# Local fallback makes the project runnable even before an API key is configured.
SYNONYMS = {
    "chest pain": [
        "chest pain", "pain in my chest", "chest hurts",
        "pressure in my chest", "tightness in my chest"
    ],
    "difficulty breathing": [
        "difficulty breathing", "hard to breathe", "can't breathe",
        "cannot breathe", "struggling to breathe", "trouble breathing",
        "breathing difficulty"
    ],
    "shortness of breath": [
        "shortness of breath", "out of breath", "breathless"
    ],
    "dizziness": [
        "dizzy", "dizziness", "room is spinning", "spinning sensation",
        "lightheaded", "light headed"
    ],
    "fainting": ["fainted", "fainting", "passed out", "passing out"],
    "unconsciousness": ["unconscious", "unresponsive", "not responding"],
    "severe bleeding": ["severe bleeding", "heavy bleeding", "bleeding heavily"],
    "bleeding": ["bleeding", "blood coming out"],
    "fever": ["fever", "high temperature", "running a temperature"],
    "headache": ["headache", "head hurts", "head is hurting", "migraine"],
    "vomiting": ["vomiting", "throwing up", "threw up", "vomited"],
    "nausea": ["nauseous", "nausea", "feel like vomiting"],
    "abdominal pain": [
        "abdominal pain", "stomach pain", "stomach hurts",
        "pain in my stomach", "belly pain", "belly hurts"
    ],
    "cough": ["cough", "coughing"],
    "weakness": ["weak", "weakness", "feeling weak", "very weak"],
    "confusion": ["confused", "confusion", "not thinking clearly"],
    "seizure": ["seizure", "convulsion", "convulsions"],
    "rash": ["rash", "skin rash"],
    "back pain": ["back pain", "back hurts"],
    "neck pain": ["neck pain", "neck hurts"],
    "sore throat": ["sore throat", "throat hurts", "painful throat"],
    "diarrhea": ["diarrhea", "loose stools", "loose motions"],
    "constipation": ["constipation", "cannot pass stool"],
    "swelling": ["swelling", "swollen"],
    "palpitations": ["palpitations", "heart racing", "heart pounding"],
    "blurred vision": ["blurred vision", "blurry vision", "can't see clearly"],
    "painful urination": [
        "painful urination", "burning while urinating",
        "burning when i pee", "pain when urinating"
    ]
}

def _empty_result():
    return {
        "symptoms": [],
        "severity": "unknown",
        "duration": "Not specified",
        "existing_conditions": [],
        "vital_signs": {
            "temperature": "Not provided",
            "heart_rate": "Not provided",
            "blood_pressure": "Not provided",
            "oxygen_saturation": "Not provided"
        }
    }

def local_extract(notes: str):
    text = notes.lower()
    result = _empty_result()

    for standard, phrases in SYNONYMS.items():
        if any(phrase in text for phrase in phrases):
            result["symptoms"].append(standard)

    if any(word in text for word in ["severe", "extreme", "unbearable", "terrible"]):
        result["severity"] = "severe"
    elif any(word in text for word in ["moderate", "medium"]):
        result["severity"] = "moderate"
    elif any(word in text for word in ["mild", "slight", "minor"]):
        result["severity"] = "mild"

    duration_match = re.search(
        r"(for|since)\s+([a-z0-9\s-]+?)\s*(minutes?|hours?|days?|weeks?|months?)",
        text
    )
    if duration_match:
        result["duration"] = f"{duration_match.group(2).strip()} {duration_match.group(3)}"

    return result

def extract_patient_information(notes: str):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or OpenAI is None:
        return local_extract(notes)

    client = OpenAI(api_key=api_key)

    instructions = f"""
You are an information-extraction component for an ER intake prototype.
Do NOT diagnose the patient and do NOT assign triage priority.
Extract only information explicitly present or strongly stated in the patient's notes.

Normalize symptoms to the controlled vocabulary below:
{", ".join(STANDARD_SYMPTOMS)}

If a phrase is not safely mappable to that vocabulary, omit it.
Do not invent vital signs, duration, or medical history.
Return only the required JSON schema.
"""

    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-5-mini"),
        instructions=instructions,
        input=notes,
        text={
            "format": {
                "type": "json_schema",
                "name": "patient_intake",
                "description": "Structured ER intake information",
                "schema": SCHEMA,
                "strict": True
            }
        }
    )

    return json.loads(response.output_text)
