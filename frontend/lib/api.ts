function getApiBase(): string {
  const envUrl = process.env.NEXT_PUBLIC_API_BASE_URL?.trim();
  if (!envUrl) {
    return "http://localhost:8000/api";
  }
  const cleanUrl = envUrl.replace(/\/+$/, "");
  return cleanUrl.endsWith("/api") ? cleanUrl : `${cleanUrl}/api`;
}

const API_BASE = getApiBase();

export function getRealtimeEventsUrl() {
  return `${API_BASE}/realtime/events`;
}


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

export async function fetchEmailMonitorStatus() {
  const res = await fetch(`${API_BASE}/email/monitor/status`);
  if (!res.ok) throw new Error("Failed to fetch email monitor status");
  return res.json();
}

export async function triggerEmailPoll() {
  const res = await fetch(`${API_BASE}/email/monitor/poll`, {
    method: "POST",
  });
  if (!res.ok) throw new Error("Failed to trigger email poll");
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

export async function fetchRssSources() {
  const res = await fetch(`${API_BASE}/ingestion/rss/sources`);
  if (!res.ok) throw new Error("Failed to fetch RSS sources");
  return res.json();
}

export async function addRssSource(publication: string, language: string, edition: string, feedUrl: string) {
  const res = await fetch(`${API_BASE}/ingestion/rss/sources/add`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ publication, language, edition, feed_url: feedUrl }),
  });
  if (!res.ok) throw new Error("Failed to add custom RSS source");
  return res.json();
}

export async function fetchLiveFeedItems(limit: number = 20) {
  const res = await fetch(`${API_BASE}/ingestion/rss/live-feed?limit=${limit}`);
  if (!res.ok) throw new Error("Failed to fetch live RSS feed items");
  return res.json();
}

export async function fetchEpaperStatus() {
  const res = await fetch(`${API_BASE}/ingestion/epaper/status`);
  if (!res.ok) throw new Error("Failed to fetch ePaper status");
  return res.json();
}

export async function triggerEpaperPoll() {
  const res = await fetch(`${API_BASE}/ingestion/epaper/trigger`, {
    method: "POST",
  });
  if (!res.ok) throw new Error("Failed to trigger ePaper poll");
  return res.json();
}

export async function toggleSource(sourceId: string) {
  const res = await fetch(`${API_BASE}/sources/${sourceId}/toggle`, {
    method: "POST",
  });
  if (!res.ok) throw new Error("Failed to toggle source state");
  return res.json();
}

export async function searchEPapers(filters: {
  q?: string;
  publication?: string;
  edition?: string;
  language?: string;
  date?: string;
  date_from?: string;
  date_to?: string;
  risk_level?: string;
}) {
  const params = new URLSearchParams();
  if (filters.q) params.append("q", filters.q);
  if (filters.publication) params.append("publication", filters.publication);
  if (filters.edition) params.append("edition", filters.edition);
  if (filters.language) params.append("language", filters.language);
  if (filters.date) params.append("date", filters.date);
  if (filters.date_from) params.append("date_from", filters.date_from);
  if (filters.date_to) params.append("date_to", filters.date_to);
  if (filters.risk_level) params.append("risk_level", filters.risk_level);

  const res = await fetch(`${API_BASE}/epaper/search?${params.toString()}`);
  if (!res.ok) throw new Error("Failed to search ePaper OCR");
  return res.json();
}

export function subscribeRealtimeEvents(onEvent: (event: string, data: any) => void) {

  if (typeof window === "undefined") return () => {};
  const baseUrl = API_BASE.replace(/\/api$/, "");
  const eventSource = new EventSource(`${baseUrl}/api/realtime/events`);

  eventSource.addEventListener("processing", (e) => {
    try {
      onEvent("processing", JSON.parse(e.data));
    } catch (err) {}
  });

  eventSource.addEventListener("rss", (e) => {
    try {
      onEvent("rss", JSON.parse(e.data));
    } catch (err) {}
  });

  return () => {
    eventSource.close();
  };
}
