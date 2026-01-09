import { useState } from "react";
import { uploadFile } from "../api/uploadApi";

export default function FileUpload({ onUploadComplete }) {
  const [file, setFile] = useState(null);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState("");
  const [isClearing, setIsClearing] = useState(false);

  const handleUpload = async () => {
    if (!file) return;

    try {
      setStatus("Uploading...");
      await uploadFile(file, setProgress);
      setStatus("✅ Uploaded successfully");
      setFile(null);
      setProgress(0);
  setTimeout(() => setStatus(""), 3000);


      onUploadComplete?.();
    } catch (err) {
      console.error(err);
      setStatus("❌ Upload failed");
    }
  };

  const handleClearKnowledgeBase = async () => {
    if (!window.confirm("Clear all documents from knowledge base? This cannot be undone.")) {
      return;
    }

    try {
      setIsClearing(true);
      setStatus("Clearing knowledge base...");
      
      const response = await fetch("http://localhost:8000/admin/clear", {
        method: "POST",
        headers: { "Content-Type": "application/json" }
      });

      if (response.ok) {
        setStatus("✅ Knowledge base cleared");
        setTimeout(() => setStatus(""), 3000);
      } else {
        setStatus("❌ Failed to clear knowledge base");
      }
    } catch (err) {
      console.error(err);
      setStatus("❌ Error clearing knowledge base");
    } finally {
      setIsClearing(false);
    }
  };

  return (
    <div className="upload-box">
      <input
        type="file"
        accept=".pdf,.csv,.docx"
        onChange={(e) => setFile(e.target.files[0])}
        disabled={isClearing}
      />

      {file && (
        <>
          <button onClick={handleUpload}>Upload</button>
          <div>{progress}%</div>
        </>
      )}

      <button 
        onClick={handleClearKnowledgeBase}
        className="clear-btn"
        disabled={isClearing}
        title="Remove all documents from knowledge base"
      >
        {isClearing ? "Clearing..." : "🗑️ Clear Knowledge Base"}
      </button>

      {status && <small>{status}</small>}
    </div>
  );
}
