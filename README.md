# Patient Triage & Clinical Coding Dashboard

Academic prototype for an ER intake workflow.

## Architecture

Patient notes
-> LLM/NLP extraction
-> controlled symptom vocabulary
-> clinical coding lookup
-> deterministic triage rule engine
-> React ER queue

The LLM is intentionally NOT responsible for deciding CRITICAL/URGENT/NON_URGENT.

## Run backend

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
copy .env.example .env
python app.py
```

If no OPENAI_API_KEY is configured, the application uses a local synonym-based fallback so the project can still be demonstrated.

## Run frontend

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal.

## Important

This is an academic prototype. The triage rules and coding table are not clinical guidance. Before any real-world use, the rules, coding references, validation, security, privacy, and clinical governance would need qualified review.
