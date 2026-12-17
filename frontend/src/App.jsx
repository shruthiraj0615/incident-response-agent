
import { useState, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./App.css";

function App() {
  const [description, setDescription] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [incidents, setIncidents] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);

  const API = "https://incident-response-agent-50z6.onrender.com";

  // Fetch incident history
  const fetchIncidents = async () => {
    setHistoryLoading(true);

    try {
      const response = await fetch(`${API}/incidents`);

      if (!response.ok) {
        throw new Error("Unable to fetch incidents");
      }

      const data = await response.json();
      setIncidents(data);
    } catch (error) {
      console.error("History error:", error);
    } finally {
      setHistoryLoading(false);
    }
  };

  useEffect(() => {
    fetchIncidents();
  }, []);

  // Analyze new incident
  const analyzeIncident = async () => {
    if (!description.trim()) {
      alert("Please enter an incident description");
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const response = await fetch(`${API}/incident`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ description }),
      });

      if (!response.ok) {
        throw new Error("API request failed");
      }

      const data = await response.json();
      setResult(data);
      setDescription("");

      // Refresh history after successful analysis
      await fetchIncidents();

    } catch (error) {
      alert("Unable to connect to backend. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  // View previous incident
  const viewIncident = async (id) => {
    try {
      const response = await fetch(`${API}/incident/${id}`);

      if (!response.ok) {
        throw new Error("Unable to fetch incident");
      }

      const data = await response.json();
      setResult(data);

      window.scrollTo({
        top: 0,
        behavior: "smooth",
      });
    } catch (error) {
      alert("Unable to load incident details.");
    }
  };

  return (
    <div className="app">
      <header className="navbar">
        <h2>🛡️ Incident Response Agent</h2>
        <span className="status">● System Online</span>
      </header>

      <main className="container">
        <section className="hero">
          <p className="tag">AI POWERED SECURITY</p>
          <h1>Incident Response Dashboard</h1>
          <p>
            Detect, analyze and respond to cybersecurity incidents
            using Artificial Intelligence.
          </p>
        </section>

        <section className="panel">
          <h2>Analyze Security Incident</h2>
          <p>Describe the security incident below.</p>

          <textarea
            placeholder="Example: An employee received a suspicious phishing email..."
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />

          <button onClick={analyzeIncident} disabled={loading}>
            {loading ? "Analyzing..." : "Analyze Incident →"}
          </button>
        </section>

        {result && (
          <section className="result">
            <h2>🤖 AI Analysis Result</h2>

            <div className="result-card">
              <p>
                <strong>Incident ID:</strong> #{result.id}
              </p>
              <p>
                <strong>Description:</strong> {result.description}
              </p>
            </div>

            <div className="analysis-content">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {result.analysis || "No analysis available."}
              </ReactMarkdown>
            </div>
          </section>
        )}

        {/* Incident History */}
        <section className="panel history-section">
          <h2>📋 Incident History</h2>
          <p>View previously analyzed security incidents.</p>

          <button
            onClick={fetchIncidents}
            disabled={historyLoading}
          >
            {historyLoading ? "Loading..." : "Refresh History"}
          </button>

          {historyLoading ? (
            <p>Loading incident history...</p>
          ) : incidents.length === 0 ? (
            <p>No incidents found.</p>
          ) : (
            <div className="history-list">
              {incidents.map((incident) => (
                <div className="history-card" key={incident.id}>
                  <div>
                    <h3>Incident #{incident.id}</h3>
                    <p>{incident.description}</p>
                  </div>

                  <button
                    onClick={() => viewIncident(incident.id)}
                  >
                    View Analysis
                  </button>
                </div>
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;
