export default function ChatMessage({ message }) {
  return (
    <div className={`message ${message.role} ${message.isError ? "error" : ""}`}>
      <p>{message.text}</p>

      {message.isStreaming && (
        <span className="typing-indicator">
          <span></span><span></span><span></span>
        </span>
      )}

      {message.category && (
        <span className="category">
          Category: {message.category}
        </span>
      )}

      {message.sources && message.sources.length > 0 && (
        <div className="sources">
          <strong>Sources:</strong>
          <ul>
            {message.sources.map((source, idx) => (
              <li key={idx}>{source}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
