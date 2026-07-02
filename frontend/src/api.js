// Thin API client for the Django backend. Calls are relative ("/api/..."),
// proxied to Django by Vite in dev (see vite.config.js).

const BASE = "/api";

export async function fetchDashboard() {
  const res = await fetch(`${BASE}/dashboard/`);
  if (!res.ok) throw new Error(`Failed to load dashboard (${res.status})`);
  return res.json();
}

export async function uploadReadings(file) {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${BASE}/upload/`, { method: "POST", body: form });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Upload failed (${res.status})`);
  }
  return res.json();
}

// Charts are server-rendered PNGs. A cache-busting token forces the <img> to
// reload after a new dataset is uploaded.
export function chartUrl(name, token) {
  return `${BASE}/charts/${name}.png?v=${token}`;
}
