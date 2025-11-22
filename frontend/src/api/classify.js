const API_BASE = import.meta.env.VITE_API_BASE ?? '';

function validateFile(file) {
  if (!file) {
    throw new Error('Please select a point cloud file.');
  }
  const allowed = ['.las', '.laz', '.ply'];
  const hasValidExtension = allowed.some((ext) => file.name.toLowerCase().endsWith(ext));
  if (!hasValidExtension) {
    throw new Error(`Unsupported file type. Allowed extensions: ${allowed.join(', ')}`);
  }
}

/**
 * @param {File} file
 * @returns {Promise<import('../../../common/types/pointcloud').ClassificationResponse>}
 */
export async function classifyPointCloud(file) {
  validateFile(file);
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE}/api/classify`, {
    method: 'POST',
    body: formData,
  });

  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = payload?.detail || 'Classification request failed.';
    throw new Error(detail);
  }
  return payload;
}
