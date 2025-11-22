import { useState } from 'react';

const ACCEPTED_TYPES = '.las,.laz,.ply';

export default function UploadForm({ onUpload, isLoading }) {
  const [file, setFile] = useState(null);
  const [localError, setLocalError] = useState('');

  const handleSubmit = (event) => {
    event.preventDefault();
    if (!file) {
      setLocalError('Please choose a file to upload.');
      return;
    }
    setLocalError('');
    onUpload?.(file);
  };

  const handleFileChange = (event) => {
    setLocalError('');
    setFile(event.target.files?.[0] || null);
  };

  return (
    <form className="upload-form" onSubmit={handleSubmit}>
      <label htmlFor="point-cloud-input" className="form-label">
        Select a LiDAR file
      </label>
      <input
        id="point-cloud-input"
        type="file"
        accept={ACCEPTED_TYPES}
        onChange={handleFileChange}
        disabled={isLoading}
      />
      {localError && <p className="error-message">{localError}</p>}

      <button type="submit" disabled={isLoading}>
        {isLoading ? 'Uploading...' : 'Upload & Classify'}
      </button>
    </form>
  );
}
