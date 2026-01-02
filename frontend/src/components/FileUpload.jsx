import { useState } from "react";
import { uploadFile } from "../api/uploadApi";

export default function FileUpload({ onUploadComplete }) {
  const [file, setFile] = useState(null);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState("");

  const handleUpload = async () => {
    if (!file) return;

    try {
      setStatus("Uploading...");
      await uploadFile(file, setProgress);
      setStatus("Uploaded");
      setFile(null);
      setProgress(0);

      onUploadComplete?.();
    } catch (err) {
      console.error(err);
      setStatus("Upload failed");
    }
  };

  return (
    <div className="upload-box">
      <input
        type="file"
        accept=".pdf,.csv,.docx"
        onChange={(e) => setFile(e.target.files[0])}
      />

      {file && (
        <>
          <button onClick={handleUpload}>Upload</button>
          <div>{progress}%</div>
        </>
      )}

      {status && <small>{status}</small>}
    </div>
  );
}
