export default function ChatMessage({ message }) {
  const confidencePercentage = Math.round((message.confidence || 0) * 100);
  
  // Get color based on confidence
  const getConfidenceColor = (score) => {
    if (score >= 0.7) return "#10b981"; // green
    if (score >= 0.4) return "#f59e0b"; // amber
    return "#ef4444"; // red
  };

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

      {message.confidence !== undefined && message.confidence > 0 && (
        <div className="confidence-indicator">
          <span className="confidence-label">Confidence:</span>
          <div className="confidence-bar">
            <div 
              className="confidence-fill" 
              style={{
                width: `${confidencePercentage}%`,
                backgroundColor: getConfidenceColor(message.confidence)
              }}
            ></div>
          </div>
          <span className="confidence-value">{confidencePercentage}%</span>
        </div>
      )}

      {message.evidence && message.evidence.length > 0 && (
        <div className="evidence-section">
          <strong>📌 Supporting Evidence:</strong>
          <div className="evidence-list">
            {message.evidence.map((ev, idx) => (
              <div key={idx} className="evidence-item">
                <div className="evidence-header">
                  <span className="evidence-source">📄 {ev.source}</span>
                  <span className="evidence-confidence" style={{color: getConfidenceColor(ev.confidence)}}>
                    {Math.round(ev.confidence * 100)}%
                  </span>
                </div>
                <p className="evidence-snippet">{ev.snippet}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {message.sources && message.sources.length > 0 && !message.evidence?.length && (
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
