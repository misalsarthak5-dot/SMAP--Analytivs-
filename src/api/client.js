const BASE_URL = import.meta.env.VITE_API_BASE_URL || (import.meta.env.DEV ? '' : 'http://localhost:8000');
const DISPLAY_API_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

async function parseErrorResponse(response, fallbackPrefix = 'Request failed') {
  const rawText = await response.text().catch(() => '');
  if (rawText) {
    try {
      const parsed = JSON.parse(rawText);
      if (parsed?.detail) return parsed.detail;
    } catch {
      // Not JSON (e.g. Vite proxy connection error when backend is stopped)
    }
  }
  if (response.status >= 502 || (response.status === 500 && !rawText)) {
    return `Backend offline: unable to connect to API server at ${DISPLAY_API_URL}`;
  }
  return `${fallbackPrefix} with status ${response.status}`;
}

export async function fetchDashboard({
  source = 'youtube',
  query = '',
  range = '30d',
  depth = 'quick',
  refresh = false
} = {}) {
  const params = new URLSearchParams();
  if (source) params.set('source', source);
  if (query) params.set('query', query);
  if (range) params.set('range', range);
  if (depth) params.set('depth', depth);
  if (refresh) params.set('refresh', 'true');

  const url = `${BASE_URL}/api/dashboard?${params.toString()}`;
  let response;
  try {
    response = await fetch(url);
  } catch (err) {
    if (err.name === 'AbortError') throw err;
    throw new Error('Backend offline: unable to connect to API server at ' + DISPLAY_API_URL);
  }

  if (!response.ok) {
    throw new Error(await parseErrorResponse(response, 'Request failed'));
  }
  return response.json();
}

export async function fetchDashboardAnalysis({
  source = 'youtube',
  query = '',
  range = '30d',
  depth = 'quick'
} = {}) {
  const params = new URLSearchParams();
  if (source) params.set('source', source);
  if (query) params.set('query', query);
  if (range) params.set('range', range);
  if (depth) params.set('depth', depth);

  const url = `${BASE_URL}/api/dashboard/analysis?${params.toString()}`;
  let response;
  try {
    response = await fetch(url);
  } catch (err) {
    if (err.name === 'AbortError') throw err;
    throw new Error('Backend offline: unable to connect to API server at ' + DISPLAY_API_URL);
  }

  if (!response.ok) {
    throw new Error(await parseErrorResponse(response, 'Analysis request failed'));
  }
  return response.json();
}

export async function fetchHealth() {
  const response = await fetch(`${BASE_URL}/api/health`);
  if (!response.ok) {
    throw new Error(`Health check failed: ${response.status}`);
  }
  return response.json();
}

export async function fetchReport({
  source = 'youtube',
  query = '',
  range = '30d',
  format = 'json'
} = {}) {
  const params = new URLSearchParams({ source, query, range, format });
  const response = await fetch(`${BASE_URL}/api/report?${params.toString()}`);
  if (!response.ok) {
    throw new Error(`Report export failed: ${response.status}`);
  }
  if (format === 'csv') {
    return response.text();
  }
  return response.json();
}

export async function fetchChannelHistory(channelId, limit = 90) {
  const response = await fetch(`${BASE_URL}/api/channel/${encodeURIComponent(channelId)}/history?limit=${limit}`);
  if (!response.ok) {
    throw new Error(`History fetch failed: ${response.status}`);
  }
  return response.json();
}

export async function searchChannels(q, source = 'youtube') {
  if (!q || !q.trim()) return [];
  const params = new URLSearchParams({
    source,
    q: q.trim(),
  });
  let response;
  try {
    response = await fetch(`${BASE_URL}/api/search?${params.toString()}`);
  } catch (err) {
    if (err.name === 'AbortError') throw err;
    throw new Error('Backend offline: unable to connect to API server at ' + DISPLAY_API_URL);
  }

  if (!response.ok) {
    throw new Error(await parseErrorResponse(response, 'Search failed'));
  }
  return response.json();
}

