import { useState } from "react";

export default function ChatInput({ onSend, loading, onStop }) {
  const [text, setText] = useState("");

  const handleSend = () => {
    if (!text.trim()) return;
    onSend(text);
    setText("");
  };

  const handleStop = () => {
    if (onStop) {
      onStop();
    }
  };

  return (
    <div className="chat-input">
      <input
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyPress={(e) => {
          if (e.key === "Enter" && !loading) {
            handleSend();
          }
        }}
        placeholder="Ask something..."
        disabled={loading}
      />
      {!loading ? (
        <button onClick={handleSend} disabled={!text.trim()}>
          Send
        </button>
      ) : (
        <button onClick={handleStop} className="stop-btn">
          Stop
        </button>
      )}
    </div>
  );
}
