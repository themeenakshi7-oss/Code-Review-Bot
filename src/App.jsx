import { useEffect, useState } from "react";
import { createReview, deleteReview, getReview, listReviews } from "./api";
import IssueList from "./components/IssueList.jsx";

const SAMPLE = `import pickle
password = "hunter2"

def add(items=[]):
    try:
        items.append(eval(input()))
    except:
        pass
    return items  # TODO: handle errors properly
`;

const LANGUAGES = ["python", "javascript", "typescript", "java", "go"];

export default function App() {
  const [title, setTitle] = useState("My snippet");
  const [language, setLanguage] = useState("python");
  const [code, setCode] = useState(SAMPLE);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const refreshHistory = () =>
    listReviews().then(setHistory).catch(() => setHistory([]));

  useEffect(() => {
    refreshHistory();
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const data = await createReview({ title, language, code });
      setResult(data);
      refreshHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function openReview(id) {
    try {
      setResult(await getReview(id));
    } catch (err) {
      setError(err.message);
    }
  }

  async function removeReview(id) {
    try {
      await deleteReview(id);
      if (result?.id === id) setResult(null);
      refreshHistory();
    } catch (err) {
      setError(err.message);
    }
  }

  function handleFile(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      setCode(String(reader.result));
      setTitle(file.name);
    };
    reader.readAsText(file);
  }

  return (
    <div className="app">
      <header className="topbar">
        <h1>AI Code Review Bot</h1>
        <span className="muted small">Static analysis + optional AI review</span>
      </header>

      <div className="layout">
        <aside className="sidebar card">
          <h2>History</h2>
          {history.length === 0 && <p className="muted small">No reviews yet.</p>}
          <ul className="history">
            {history.map((r) => (
              <li key={r.id} className={result?.id === r.id ? "active" : ""}>
                <button className="link" onClick={() => openReview(r.id)}>
                  <span>{r.title}</span>
                  <span className="muted small">
                    {r.language} · score {r.score}
                  </span>
                </button>
                <button className="icon" title="Delete" onClick={() => removeReview(r.id)}>
                  ×
                </button>
              </li>
            ))}
          </ul>
        </aside>

        <main className="main">
          <form className="card form" onSubmit={handleSubmit}>
            <div className="row">
              <input
                className="input grow"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Title"
                maxLength={120}
              />
              <select
                className="input"
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
              >
                {LANGUAGES.map((l) => (
                  <option key={l} value={l}>
                    {l}
                  </option>
                ))}
              </select>
              <label className="btn ghost file">
                Upload file
                <input type="file" accept=".py,.js,.jsx,.ts,.tsx,.java,.go,.txt" onChange={handleFile} hidden />
              </label>
            </div>

            <textarea
              className="input code"
              value={code}
              onChange={(e) => setCode(e.target.value)}
              spellCheck={false}
              rows={14}
            />

            <div className="row end">
              {error && <span className="error">{error}</span>}
              <button className="btn primary" type="submit" disabled={loading || !code.trim()}>
                {loading ? "Reviewing…" : "Review code"}
              </button>
            </div>
          </form>

          {result && (
            <section className="card result">
              <div className="result-head">
                <div>
                  <h2>{result.title}</h2>
                  <span className="muted small">
                    {result.language} · {new Date(result.created_at).toLocaleString()}
                  </span>
                </div>
                <div className={`score ${result.score >= 80 ? "good" : result.score >= 50 ? "mid" : "bad"}`}>
                  {result.score}
                  <span>/100</span>
                </div>
              </div>
              <IssueList issues={result.issues} />
            </section>
          )}
        </main>
      </div>
    </div>
  );
}
