# IMPORTANT:
# This is a demonstration rule engine for the assignment.
# It is not a medical device or a substitute for clinician triage.

CRITICAL_SYMPTOMS = {
    "chest pain",
    "difficulty breathing",
    "shortness of breath",
    "unconsciousness",
    "severe bleeding",
    "seizure"
}

URGENT_SYMPTOMS = {
    "fainting",
    "bleeding",
    "fever",
    "vomiting",
    "abdominal pain",
    "dizziness",
    "weakness",
    "confusion",
    "palpitations",
    "blurred vision"
}

def determine_priority(patient):
    symptoms = set(patient.get("symptoms", []))
    severity = patient.get("severity", "unknown")

    critical_matches = sorted(symptoms & CRITICAL_SYMPTOMS)
    if critical_matches:
        return "CRITICAL", [
            f"Critical symptom detected: {item}"
            for item in critical_matches
        ]

    if severity == "severe":
        return "URGENT", ["Severe symptom severity reported"]

    urgent_matches = sorted(symptoms & URGENT_SYMPTOMS)
    if urgent_matches:
        return "URGENT", [
            f"Urgent symptom detected: {item}"
            for item in urgent_matches
        ]

    return "NON_URGENT", ["No configured critical or urgent trigger detected"]
