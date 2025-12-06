import React, { useState } from "react";
import { ingestEmail } from "../../services/api";

export default function IngestModal() {
  const [isOpen, setIsOpen] = useState(false);
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleIngest = async () => {
    setLoading(true);
    try {
      const data = await ingestEmail(text);
      setResult(data);
    } catch (error) {
      alert("Extraction failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <button
        onClick={() => setIsOpen(true)}
        style={{
          position: "absolute",
          top: 20,
          left: 60,
          zIndex: 1000,
          background: "white",
          padding: "10px",
          borderRadius: "4px",
          border: "1px solid #ddd",
          cursor: "pointer",
        }}
      >
        📥 Import Order
      </button>

      {isOpen && (
        <div
          style={{
            position: "fixed",
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: "rgba(0,0,0,0.5)",
            zIndex: 3000,
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
          }}
        >
          <div
            style={{
              background: "white",
              padding: "20px",
              borderRadius: "8px",
              width: "500px",
              maxHeight: "80vh",
              overflowY: "auto",
            }}
          >
            <h3>Extract Order from Text</h3>
            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Paste email content here..."
              rows={6}
              style={{ width: "100%", marginBottom: "10px" }}
            />
            <div style={{ display: "flex", gap: "10px", marginBottom: "15px" }}>
              <button onClick={handleIngest} disabled={loading}>
                {loading ? "Extracting..." : "Extract JSON"}
              </button>
              <button onClick={() => setIsOpen(false)}>Close</button>
            </div>

            {result && (
              <div
                style={{
                  background: "#f8f9fa",
                  padding: "10px",
                  borderRadius: "4px",
                }}
              >
                <h4>Extracted Data (Confidence: {result.confidence_score})</h4>
                <pre style={{ fontSize: "0.8rem", overflowX: "auto" }}>
                  {JSON.stringify(result, null, 2)}
                </pre>
              </div>
            )}
          </div>
        </div>
      )}
    </>
  );
}
