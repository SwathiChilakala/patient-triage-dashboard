import { useMemo, useState } from "react";
import axios from "axios";

const API_URL = "http://localhost:5000/api";

function PatientForm({ onAnalyzed }) {
  const [notes, setNotes] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();

    if (!notes.trim()) return;

    setLoading(true);

    try {
      const response = await axios.post(`${API_URL}/analyze`, { notes });
      onAnalyzed({
        id: crypto.randomUUID(),
        createdAt: new Date().toLocaleTimeString(),
        notes,
        ...response.data
      });
      setNotes("");
    } catch (error) {
      alert(error.response?.data?.error || "Could not analyze patient.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="panel">
      <div className="panel-title">
        <div>
          <p className="eyebrow">ER INTAKE</p>
          <h2>New Patient</h2>
        </div>
        <span className="status-dot">LIVE</span>
      </div>

      <form onSubmit={handleSubmit}>
        <label>Patient notes</label>
        <textarea
          value={notes}
          onChange={(event) => setNotes(event.target.value)}
          placeholder='Example: "My chest has been hurting badly for 20 minutes and I cannot breathe properly."'
        />

        <button type="submit" disabled={loading}>
          {loading ? "Analyzing..." : "Analyze Patient"}
        </button>
      </form>

      <div className="examples">
        <span>Try:</span>
        <button type="button" onClick={() => setNotes("My chest hurts badly and I cannot breathe properly.")}>
          Chest pain
        </button>
        <button type="button" onClick={() => setNotes("The room is spinning and I feel very weak.")}>
          Dizziness
        </button>
        <button type="button" onClick={() => setNotes("I have been throwing up since this morning and my stomach hurts.")}>
          Vomiting
        </button>
      </div>
    </section>
  );
}

function PatientCard({ patient, position }) {
  const data = patient.patient_data;

  return (
    <article className={`patient-card ${patient.priority.toLowerCase()}`}>
      <div className="card-top">
        <div>
          <span className="queue-number">#{position}</span>
          <span className="patient-time">{patient.createdAt}</span>
        </div>
        <span className="priority-badge">{patient.priority}</span>
      </div>

      <p className="notes">"{patient.notes}"</p>

      <div className="details">
        <div>
          <span>Symptoms</span>
          <strong>{data.symptoms.length ? data.symptoms.join(", ") : "None detected"}</strong>
        </div>
        <div>
          <span>Severity</span>
          <strong>{data.severity}</strong>
        </div>
        <div>
          <span>Duration</span>
          <strong>{data.duration}</strong>
        </div>
        <div>
          <span>Clinical code</span>
          <strong>{patient.clinical_code.code}</strong>
        </div>
      </div>

      <div className="reason">
        <strong>Rule result:</strong> {patient.priority_reasons.join("; ")}
      </div>
    </article>
  );
}

function App() {
  const [patients, setPatients] = useState([]);

  function addPatient(patient) {
    setPatients((current) => [patient, ...current]);
  }

  const sortedPatients = useMemo(() => {
    const order = { CRITICAL: 1, URGENT: 2, NON_URGENT: 3 };
    return [...patients].sort(
      (a, b) => order[a.priority] - order[b.priority]
    );
  }, [patients]);

  const counts = {
    critical: patients.filter((p) => p.priority === "CRITICAL").length,
    urgent: patients.filter((p) => p.priority === "URGENT").length,
    nonUrgent: patients.filter((p) => p.priority === "NON_URGENT").length
  };

  return (
    <div className="app">
      <header className="topbar">
        <div>
          <p className="eyebrow">HEALTHCARE AI • ASSIGNMENT PROJECT</p>
          <h1>Patient Triage & Clinical Coding</h1>
          <p className="subtitle">
            AI-assisted intake extraction with deterministic priority rules.
          </p>
        </div>
        <div className="system-status">
          <span className="pulse"></span>
          System online
        </div>
      </header>

      <main className="layout">
        <PatientForm onAnalyzed={addPatient} />

        <section className="panel queue-panel">
          <div className="panel-title">
            <div>
              <p className="eyebrow">EMERGENCY ROOM</p>
              <h2>Live Queue</h2>
            </div>
            <span>{patients.length} patients</span>
          </div>

          <div className="stats">
            <div><strong>{counts.critical}</strong><span>Critical</span></div>
            <div><strong>{counts.urgent}</strong><span>Urgent</span></div>
            <div><strong>{counts.nonUrgent}</strong><span>Non-urgent</span></div>
          </div>

          <div className="queue">
            {sortedPatients.length === 0 ? (
              <div className="empty">
                <h3>No patients yet</h3>
                <p>Submit patient intake notes to populate the ER queue.</p>
              </div>
            ) : (
              sortedPatients.map((patient, index) => (
                <PatientCard
                  key={patient.id}
                  patient={patient}
                  position={index + 1}
                />
              ))
            )}
          </div>
        </section>
      </main>

      <footer>
        Prototype for academic demonstration only. It does not provide medical diagnosis or replace professional clinical judgment.
      </footer>
    </div>
  );
}

export default App;
