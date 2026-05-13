const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';

async function getResponseError(response, fallbackMessage) {
  try {
    const data = await response.json();

    if (data.detail) {
      return typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
    }
  } catch {
    return fallbackMessage;
  }

  return fallbackMessage;
}

async function requestJson(path, fallbackMessage, options) {
  const response = await fetch(`${API_BASE_URL}${path}`, options);

  if (!response.ok) {
    throw new Error(await getResponseError(response, fallbackMessage));
  }

  return response.json();
}

export async function fetchSummary() {
  return requestJson('/summary', 'Failed to fetch summary');
}

export async function fetchTracks() {
  return requestJson('/tracks', 'Failed to fetch tracks');
}

export async function fetchTrack(trackId) {
  return requestJson(`/tracks/${trackId}`, 'Failed to fetch track');
}

export async function fetchEvents() {
  return requestJson('/events', 'Failed to fetch events');
}

export async function fetchHeatmap() {
  return requestJson('/heatmap', 'Failed to fetch heatmap');
}

export async function fetchClusters() {
  return requestJson('/clusters', 'Failed to fetch clusters');
}

export async function uploadAnalysis(file) {
  const formData = new FormData();
  formData.append('file', file);

  return requestJson('/upload-analysis', 'Failed to upload analysis file', {
    body: formData,
    method: 'POST',
  });
}

export async function uploadVideo(file) {
  const formData = new FormData();
  formData.append('file', file);

  return requestJson('/upload-video', 'Failed to upload video file', {
    body: formData,
    method: 'POST',
  });
}

export async function processVideo(file) {
  const formData = new FormData();
  formData.append('file', file);

  return requestJson('/process-video', 'Failed to process video file', {
    body: formData,
    method: 'POST',
  });
}

export function getSourceFrameUrl(cacheKey) {
  const query = cacheKey ? `?t=${cacheKey}` : '';
  return `${API_BASE_URL}/source-frame${query}`;
}
