import { useState } from "react";

function App() {
  const [file, setFile] = useState(null);
  const [jd, setJd] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState("");

  const uploadResume = async () => {
    if (!file) {
      alert("Please select a file");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
      setUploadStatus("Uploading...");
      const res = await fetch("http://127.0.0.1:8000/upload/", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();
      setUploadStatus("✅ Resume uploaded successfully!");
    } catch (err) {
      setUploadStatus("❌ Upload failed");
    }
  };

  const analyze = async () => {
    if (!jd.trim()) {
      alert("Enter job description");
      return;
    }

    const formData = new FormData();
    formData.append("jd_text", jd);

    setLoading(true);
    setResult(null);

    try {
      const res = await fetch("http://127.0.0.1:8000/analyze/", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();
      setResult(data);
    } catch (err) {
      alert("Error connecting to server");
    }

    setLoading(false);
  };

  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(to right, #0f172a, #020617)",
      color: "white",
      padding: "40px",
      textAlign: "center"
    }}>
      <h1 style={{ fontSize: "42px", marginBottom: "10px" }}>
        🚀 AI Career Copilot
      </h1>

      <p style={{ opacity: 0.7 }}>
        Smart resume analysis using AI
      </p>

      <br />

      {/* FILE UPLOAD */}
      <input
        type="file"
        onChange={(e) => setFile(e.target.files[0])}
      />

      <br /><br />

      <button style={btnStyle} onClick={uploadResume}>
        Upload Resume
      </button>

      <p style={{ marginTop: "10px", fontSize: "14px" }}>
        {uploadStatus}
      </p>

      <br />

      {/* JD INPUT */}
      <textarea
        placeholder="Paste Job Description here..."
        value={jd}
        onChange={(e) => setJd(e.target.value)}
        style={{
          width: "60%",
          height: "160px",
          borderRadius: "12px",
          padding: "15px",
          background: "#1e293b",
          color: "white",
          border: "1px solid #334155"
        }}
      />

      <br /><br />

      {/* ANALYZE BUTTON */}
      <button style={btnStyle} onClick={analyze}>
        {loading ? "Analyzing..." : "Analyze Match"}
      </button>

      {/* RESULT */}
      {result && (
        <div style={{
          marginTop: "40px",
          background: "#1e293b",
          padding: "25px",
          borderRadius: "15px",
          width: "70%",
          marginInline: "auto",
          textAlign: "left"
        }}>
          <h2 style={{ textAlign: "center" }}>
            🎯 Match Score: {result.match_score}%
          </h2>

          <h3 style={{ marginTop: "20px" }}>🧠 AI Suggestions</h3>

          <pre style={{
  whiteSpace: "pre-wrap",
  lineHeight: "1.6",
  background: "#020617",
  padding: "15px",
  borderRadius: "10px",
  marginTop: "10px",
  maxHeight: "400px",
  overflowY: "auto"
}}>
  {result.suggestions}
</pre>
        </div>
      )}
    </div>
  );
}

const btnStyle = {
  padding: "12px 24px",
  background: "#6366f1",
  border: "none",
  borderRadius: "10px",
  color: "white",
  cursor: "pointer",
  fontWeight: "bold",
  transition: "0.2s"
};

export default App;