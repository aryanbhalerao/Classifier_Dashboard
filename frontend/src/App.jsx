import { useEffect, useState } from "react";
import { fetchDashboard, uploadReadings } from "./api.js";
import ResultsTable from "./components/ResultsTable.jsx";
import Dashboard from "./components/Dashboard.jsx";

export default function App() {
  const [tab, setTab] = useState("results");
  const [data, setData] = useState({ readings: [], metrics: {} });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  // Bumped whenever the dataset changes, to bust server-rendered chart caches.
  const [version, setVersion] = useState(0);

  async function load() {
    setLoading(true);
    setError("");
    try {
      setData(await fetchDashboard());
      setVersion((v) => v + 1);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleUpload(event) {
    const file = event.target.files?.[0];
    event.target.value = ""; // allow re-selecting the same file
    if (!file) return;
    setLoading(true);
    setError("");
    try {
      setData(await uploadReadings(file));
      setVersion((v) => v + 1);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <header className="topbar">
        <h1>Component Classifier Dashboard</h1>
        <label className="upload-btn">
          Browse…
          <input type="file" accept=".json,application/json" onChange={handleUpload} hidden />
        </label>
      </header>

      {error && <div className="error">{error}</div>}
      {loading && <div className="loading">Loading…</div>}

      <nav className="tabs">
        <button
          className={tab === "results" ? "tab active" : "tab"}
          onClick={() => setTab("results")}
        >
          Results
        </button>
        <button
          className={tab === "dashboard" ? "tab active" : "tab"}
          onClick={() => setTab("dashboard")}
        >
          Dashboard
        </button>
      </nav>

      <main className="content">
        {tab === "results" ? (
          <ResultsTable readings={data.readings} />
        ) : (
          <Dashboard metrics={data.metrics} version={version} />
        )}
      </main>
    </div>
  );
}
