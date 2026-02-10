import { useMemo, useState } from "react";

const API = "http://127.0.0.1:8001";

export default function App() {
  const [uploading, setUploading] = useState(false);
  const [uploadedInfo, setUploadedInfo] = useState(null);

  const [topics, setTopics] = useState([]);
  const [selectedTopicIdx, setSelectedTopicIdx] = useState(null);

  const [cards, setCards] = useState([]);
  const [i, setI] = useState(0);
  const [showAnswer, setShowAnswer] = useState(false);

  async function handleUpload(e) {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setUploadedInfo(null);
    setTopics([]);
    setSelectedTopicIdx(null);
    setCards([]);
    setI(0);
    setShowAnswer(false);

    try {
      const form = new FormData();
      form.append("pdf", file);

      const res = await fetch(`${API}/upload`, {
        method: "POST",
        body: form,
      });

      if (!res.ok) {
        const text = await res.text();
        throw new Error(`Upload failed: ${res.status} ${text}`);
      }

      const data = await res.json();
      setUploadedInfo(data);

      const tRes = await fetch(`${API}/topics`);
      if (!tRes.ok) {
        const text = await tRes.text();
        throw new Error(`Topics failed: ${tRes.status} ${text}`);
      }
      const tData = await tRes.json();
      setTopics(tData.topics || []);
    } catch (err) {
      setUploadedInfo({ error: err.message });
    } finally {
      setUploading(false);
    }
  }

  async function loadCards(topicIdx) {
    setSelectedTopicIdx(topicIdx);
    setI(0);
    setShowAnswer(false);

    try {
      const res = await fetch(`${API}/cards?topic_idx=${topicIdx}`);
      if (!res.ok) {
        const text = await res.text();
        throw new Error(`Cards failed: ${res.status} ${text}`);
      }
      const data = await res.json();
      setCards(data.cards || []);
    } catch (err) {
      setUploadedInfo({ error: err.message });
    }
  }

  const current = cards[i] || null;

  const progress = useMemo(() => {
    if (!cards.length) return 0;
    return Math.round(((i + 1) / cards.length) * 100);
  }, [i, cards.length]);

  return (
    <div style={{ maxWidth: 900, margin: "40px auto", fontFamily: "system-ui" }}>
      <h1>StudyAid — Definition Flashcards</h1>

      <div style={{ padding: 16, border: "1px solid #ddd", borderRadius: 12 }}>
        <h3>1) Upload a PDF</h3>
        <input type="file" accept="application/pdf" onChange={handleUpload} />
        {uploading && <p>Uploading / processing…</p>}
        {uploadedInfo?.error && <p style={{ color: "crimson" }}>{uploadedInfo.error}</p>}
        {uploadedInfo && !uploadedInfo.error && (
          <p>
            Loaded <b>{uploadedInfo.pdf}</b> — Topics: {uploadedInfo.topicCount ?? "?"}, Cards:{" "}
            {uploadedInfo.cardCount ?? "?"}
          </p>
        )}
      </div>

      <div style={{ marginTop: 20, padding: 16, border: "1px solid #ddd", borderRadius: 12 }}>
        <h3>2) Choose a topic</h3>
        {!topics.length && <p>No topics yet (upload a PDF first).</p>}
        {!!topics.length && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
            {topics.slice(0, 50).map((t) => (
              <button
                key={t.idx}
                onClick={() => loadCards(t.idx)}
                style={{
                  textAlign: "left",
                  padding: 10,
                  borderRadius: 10,
                  border: t.idx === selectedTopicIdx ? "2px solid black" : "1px solid #ccc",
                  background: "white",
                  cursor: "pointer",
                }}
              >
                <div style={{ fontWeight: 600 }}>{t.title}</div>
                <div style={{ color: "#555" }}>
                  p{t.start}–{t.end === 10 ** 9 ? "end" : t.end}
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      <div style={{ marginTop: 20, padding: 16, border: "1px solid #ddd", borderRadius: 12 }}>
        <h3>3) Study</h3>
        {!cards.length && <p>Select a topic to load flashcards.</p>}

        {!!cards.length && current && (
          <>
            <div style={{ display: "flex", justifyContent: "space-between" }}>
              <div>
                Card <b>{i + 1}</b> / {cards.length} ({progress}%)
              </div>
              <div style={{ color: "#555" }}>p{current.source_page}</div>
            </div>

            <div style={{ marginTop: 12, padding: 14, border: "1px solid #eee", borderRadius: 10 }}>
              <div style={{ fontSize: 18, fontWeight: 700 }}>{current.front}</div>
              {showAnswer && <div style={{ marginTop: 10, lineHeight: 1.5 }}>{current.back}</div>}
            </div>

            <div style={{ marginTop: 12, display: "flex", gap: 10, flexWrap: "wrap" }}>
              <button
                onClick={() => setShowAnswer((s) => !s)}
                style={{
                  padding: "10px 14px",
                  borderRadius: 10,
                  border: "1px solid #ccc",
                  background: "white",
                }}
              >
                {showAnswer ? "Hide answer" : "Show answer"}
              </button>

              <button
                onClick={() => {
                  setI((x) => Math.max(0, x - 1));
                  setShowAnswer(false);
                }}
                disabled={i === 0}
                style={{
                  padding: "10px 14px",
                  borderRadius: 10,
                  border: "1px solid #ccc",
                  background: "white",
                }}
              >
                Prev
              </button>

              <button
                onClick={() => {
                  setI((x) => Math.min(cards.length - 1, x + 1));
                  setShowAnswer(false);
                }}
                disabled={i >= cards.length - 1}
                style={{
                  padding: "10px 14px",
                  borderRadius: 10,
                  border: "1px solid #ccc",
                  background: "white",
                }}
              >
                Next
              </button>

              <button
                onClick={() => {
                  const copy = [...cards];
                  for (let k = copy.length - 1; k > 0; k--) {
                    const r = Math.floor(Math.random() * (k + 1));
                    [copy[k], copy[r]] = [copy[r], copy[k]];
                  }
                  setCards(copy);
                  setI(0);
                  setShowAnswer(false);
                }}
                style={{
                  padding: "10px 14px",
                  borderRadius: 10,
                  border: "1px solid #ccc",
                  background: "white",
                }}
              >
                Shuffle
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
