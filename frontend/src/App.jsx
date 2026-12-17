
import { useState } from "react";
import "./App.css";

function App() {
  const [description, setDescription] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const API = "https://incident-response-agent-50z6.onrender.com";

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
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ description }),
      });

      if (!response.ok) throw new Error("API request failed");

      const data = await response.json();
      setResult(data);
    } catch (error) {
      alert("Unable to connect to backend. Please try again.");
    } finally {
      setLoading(false);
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
            <h2>AI Analysis Result</h2>
            <pre>{JSON.stringify(result, null, 2)}</pre>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
