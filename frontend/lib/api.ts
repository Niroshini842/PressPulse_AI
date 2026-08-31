function getApiBase(): string {
  const envUrl = process.env.NEXT_PUBLIC_API_BASE_URL?.trim();
  if (!envUrl) {
    return "http://localhost:8000/api";
  }
  const cleanUrl = envUrl.replace(/\/+$/, "");
  return cleanUrl.endsWith("/api") ? cleanUrl : `${cleanUrl}/api`;
}

const API_BASE = getApiBase();


export async function resetDemo() {
  const res = await fetch(`${API_BASE}/demo/reset`, { method: "POST" });
  if (!res.ok) throw new Error("Failed to reset demo state");
  return res.json();
}

export async function fetchSummary() {
  const res = await fetch(`${API_BASE}/dashboard/summary`);
  if (!res.ok) throw new Error("Failed to fetch dashboard summary");
  return res.json();
}

export async function fetchSources() {
  const res = await fetch(`${API_BASE}/sources`);
  if (!res.ok) throw new Error("Failed to fetch sources");
  return res.json();
}

export async function harvestSource(sourceId: string) {
  const res = await fetch(`${API_BASE}/sources/${sourceId}/harvest`, {
    method: "POST",
  });
  if (!res.ok) throw new Error("Failed to harvest source");
  return res.json();
}

export async function fetchSourceArticles(sourceId: string) {
  const res = await fetch(`${API_BASE}/sources/${sourceId}/articles`);
  if (!res.ok) throw new Error("Failed to fetch source articles");
  return res.json();
}

export async function fetchDocuments() {
  const res = await fetch(`${API_BASE}/documents`);
  if (!res.ok) throw new Error("Failed to fetch documents");
  return res.json();
}

export async function fetchArticles(filters?: { publication?: string; language?: string; sentiment?: string; risk?: string }) {
  const params = new URLSearchParams();
  if (filters?.publication) params.append("publication", filters.publication);
  if (filters?.language) params.append("language", filters.language);
  if (filters?.sentiment) params.append("sentiment", filters.sentiment);
  if (filters?.risk) params.append("risk", filters.risk);

  const res = await fetch(`${API_BASE}/articles?${params.toString()}`);
  if (!res.ok) throw new Error("Failed to fetch articles");
  return res.json();
}

export async function fetchAlerts() {
  const res = await fetch(`${API_BASE}/alerts`);
  if (!res.ok) throw new Error("Failed to fetch alerts");
  return res.json();
}

export async function updateAlertStatus(alertId: string, status: string) {
  const res = await fetch(`${API_BASE}/alerts/${alertId}/status`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  if (!res.ok) throw new Error("Failed to update alert status");
  return res.json();
}

export async function fetchEvidence(articleOrAlertId: string) {
  const res = await fetch(`${API_BASE}/articles/${articleOrAlertId}/evidence`);
  if (!res.ok) throw new Error("Failed to fetch evidence chain");
  return res.json();
}

export async function fetchEmailInbox() {
  const res = await fetch(`${API_BASE}/email/inbox`);
  if (!res.ok) throw new Error("Failed to fetch email inbox");
  return res.json();
}

export async function processEmail(emailId: string) {
  const res = await fetch(`${API_BASE}/email/${emailId}/process`, {
    method: "POST",
  });
  if (!res.ok) throw new Error("Failed to process email clipping");
  return res.json();
}

export async function fetchProcessingJobs() {
  const res = await fetch(`${API_BASE}/processing/jobs`);
  if (!res.ok) throw new Error("Failed to fetch processing jobs");
  return res.json();
}

export async function triggerRssHarvest() {
  const res = await fetch(`${API_BASE}/ingestion/rss/trigger`, {
    method: "POST",
  });
  if (!res.ok) throw new Error("Failed to trigger RSS harvest");
  return res.json();
}

export async function fetchRssStatus() {
  const res = await fetch(`${API_BASE}/ingestion/rss/status`);
  if (!res.ok) throw new Error("Failed to fetch RSS status");
  return res.json();
}
