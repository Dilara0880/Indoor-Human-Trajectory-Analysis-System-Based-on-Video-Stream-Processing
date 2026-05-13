import { useState } from 'react';

function UploadVideoForm({ isProcessing, isUploading, message, onProcess, onUpload }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [inputKey, setInputKey] = useState(0);

  async function handleSubmit(event, action) {
    event.preventDefault();

    if (!selectedFile) {
      return;
    }

    const uploaded = await action(selectedFile);

    if (uploaded) {
      setSelectedFile(null);
      setInputKey((currentKey) => currentKey + 1);
    }
  }

  return (
    <form className="upload-card upload-form" onSubmit={(event) => handleSubmit(event, onUpload)}>
      <label className="file-input">
        <span>Source video</span>
        <input
          accept=".mp4,.avi,.mov,video/mp4,video/quicktime,video/x-msvideo"
          disabled={isUploading || isProcessing}
          key={inputKey}
          type="file"
          onChange={(event) => setSelectedFile(event.target.files?.[0] || null)}
        />
      </label>
      <div className="upload-actions">
        <button disabled={!selectedFile || isUploading || isProcessing} type="submit">
          {isUploading ? 'Uploading...' : 'Upload video'}
        </button>
        <button
          disabled={!selectedFile || isUploading || isProcessing}
          type="button"
          onClick={(event) => handleSubmit(event, onProcess)}
        >
          {isProcessing ? 'Processing...' : 'Process video'}
        </button>
      </div>
      {message && <p className="upload-message">{message}</p>}
    </form>
  );
}

export default UploadVideoForm;
