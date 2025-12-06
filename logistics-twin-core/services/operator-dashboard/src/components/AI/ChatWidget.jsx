import React, { useState, useRef, useEffect } from "react";
import { sendChatQuery } from "../../services/api";
import { MessageSquare, X, Send } from "lucide-react";

export default function ChatWidget() {
  const [sessionId] = useState(
    () => "session-" + Math.random().toString(36).substr(2, 9)
  );
  const [isOpen, setIsOpen] = useState(false);
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([
    {
      role: "agent",
      text: "Hello! I am your Logistics Copilot. Ask me about fleet status or protocols.",
    },
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current)
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMsg = { role: "user", text: input };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setIsLoading(true);

    try {
      // Pass session_id to backend
      const data = await axios.post("/ai/chat/query", {
        query: userMsg.text,
        session_id: sessionId,
      });

      setMessages((prev) => [...prev, { role: "agent", text: data.response }]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        { role: "agent", text: "Error connecting to AI Advisor." },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div style={{ position: "absolute", bottom: 20, right: 20, zIndex: 2000 }}>
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          style={{
            background: "#2980b9",
            color: "white",
            border: "none",
            borderRadius: "50%",
            width: "60px",
            height: "60px",
            cursor: "pointer",
            boxShadow: "0 4px 10px rgba(0,0,0,0.2)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <MessageSquare size={28} />
        </button>
      )}

      {isOpen && (
        <div
          style={{
            width: "350px",
            height: "500px",
            background: "white",
            borderRadius: "12px",
            boxShadow: "0 5px 20px rgba(0,0,0,0.2)",
            display: "flex",
            flexDirection: "column",
            overflow: "hidden",
          }}
        >
          {/* Header */}
          <div
            style={{
              background: "#2980b9",
              color: "white",
              padding: "15px",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <strong>Logistics Copilot</strong>
            <X size={20} cursor="pointer" onClick={() => setIsOpen(false)} />
          </div>

          {/* Messages */}
          <div
            ref={scrollRef}
            style={{
              flex: 1,
              padding: "15px",
              overflowY: "auto",
              background: "#f4f6f7",
            }}
          >
            {messages.map((m, i) => (
              <div
                key={i}
                style={{
                  marginBottom: "10px",
                  textAlign: m.role === "user" ? "right" : "left",
                }}
              >
                <div
                  style={{
                    display: "inline-block",
                    padding: "10px",
                    borderRadius: "8px",
                    background: m.role === "user" ? "#3498db" : "white",
                    color: m.role === "user" ? "white" : "#2c3e50",
                    maxWidth: "80%",
                    boxShadow: "0 1px 2px rgba(0,0,0,0.1)",
                    fontSize: "0.9rem",
                  }}
                >
                  {m.text}
                </div>
              </div>
            ))}
            {isLoading && (
              <div
                style={{
                  color: "#999",
                  fontSize: "0.8rem",
                  fontStyle: "italic",
                }}
              >
                Advisor is thinking...
              </div>
            )}
          </div>

          {/* Input */}
          <div
            style={{
              padding: "10px",
              borderTop: "1px solid #ddd",
              display: "flex",
            }}
          >
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === "Enter" && handleSend()}
              placeholder="Ask a question..."
              style={{
                flex: 1,
                padding: "10px",
                border: "1px solid #ddd",
                borderRadius: "4px",
                outline: "none",
              }}
            />
            <button
              onClick={handleSend}
              style={{
                background: "transparent",
                border: "none",
                color: "#2980b9",
                cursor: "pointer",
                marginLeft: "10px",
              }}
            >
              <Send size={20} />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
