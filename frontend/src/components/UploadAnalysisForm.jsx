import { useState } from 'react';

function UploadAnalysisForm({ isUploading, message, onUpload }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [inputKey, setInputKey] = useState(0);

  async function handleSubmit(event) {
    event.preventDefault();

    if (!selectedFile) {
      return;
    }

    const uploaded = await onUpload(selectedFile);

    if (uploaded) {
      setSelectedFile(null);
      setInputKey((currentKey) => currentKey + 1);
    }
  }

  return (
    <form className="upload-card upload-form" onSubmit={handleSubmit}>
      <label className="file-input">
        <span>Analysis JSON</span>
        <input
          accept=".json,application/json"
          disabled={isUploading}
          key={inputKey}
          type="file"
          onChange={(event) => setSelectedFile(event.target.files?.[0] || null)}
        />
      </label>
      <button disabled={!selectedFile || isUploading} type="submit">
        {isUploading ? 'Uploading...' : 'Upload'}
      </button>
      {message && <p className="upload-message">{message}</p>}
    </form>
  );
}

export default UploadAnalysisForm;
