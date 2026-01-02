export default function ChatMessage({ message }) {
  return (
    <div className={`message ${message.role}`}>
      <p>{message.text}</p>

      {message.category && (
        <span className="category">
          Category: {message.category}
        </span>
      )}
    </div>
  );
}
