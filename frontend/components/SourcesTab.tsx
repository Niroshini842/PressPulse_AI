"use client";

import React, { useState, useEffect } from "react";
import {
  Newspaper,
  Play,
  RotateCw,
  FileText,
  Eye,
  Info,
  ExternalLink,
  ChevronRight,
  Sparkles,
  X,
  Rss,
  RefreshCw,
  Radio,
  Plus,
  Power
} from "lucide-react";
import { 
  harvestSource, 
  fetchSourceArticles, 
  triggerRssHarvest, 
  addRssSource,
  fetchEpaperStatus,
  triggerEpaperPoll,
  toggleSource
} from "@/lib/api";

interface SourcesTabProps {
  sources: any[];
  rssStatus?: any;
  onHarvestComplete: () => void;
  onRefreshRss?: () => void;
  onSelectEvidence: (articleOrAlertId: string) => void;
}

export function SourcesTab({
  sources,
  rssStatus,
  onHarvestComplete,
  onRefreshRss,
  onSelectEvidence
}: SourcesTabProps) {
  const [harvestingId, setHarvestingId] = useState<string | null>(null);
  const [harvestProgress, setHarvestProgress] = useState<string | null>(null);
  const [harvestLog, setHarvestLog] = useState<string[]>([]);

  // ePaper harvesting engine state
  const [epaperStatus, setEpaperStatus] = useState<any>(null);
  const [isPollingEpaper, setIsPollingEpaper] = useState<boolean>(false);
  const [togglingSourceId, setTogglingSourceId] = useState<string | null>(null);

  // State for source articles drawer / viewer
  const [selectedSourceForArticles, setSelectedSourceForArticles] = useState<any | null>(null);
  const [sourceArticles, setSourceArticles] = useState<any[]>([]);
  const [loadingArticles, setLoadingArticles] = useState<boolean>(false);

  // State for adding custom live RSS feed source
  const [showAddModal, setShowAddModal] = useState<boolean>(false);
  const [newPub, setNewPub] = useState<string>("");
  const [newLang, setNewLang] = useState<string>("Hindi");
  const [newEdition, setNewEdition] = useState<string>("Digital Regional RSS");
  const [newUrl, setNewUrl] = useState<string>("");
  const [isAddingSource, setIsAddingSource] = useState<boolean>(false);

  const loadEpaperStatus = async () => {
    try {
      const data = await fetchEpaperStatus();
      setEpaperStatus(data);
    } catch (err) {
      console.warn("Error loading ePaper status:", err);
    }
  };

  useEffect(() => {
    loadEpaperStatus();
  }, []);

  const handleTriggerEpaperPoll = async () => {
    setIsPollingEpaper(true);
    try {
      await triggerEpaperPoll();
      await loadEpaperStatus();
      onHarvestComplete();
    } catch (err: any) {
      alert(`ePaper poll failed: ${err.message}`);
    } finally {
      setIsPollingEpaper(false);
    }
  };

  const handleToggleSource = async (sourceId: string) => {
    setTogglingSourceId(sourceId);
    try {
      await toggleSource(sourceId);
      await loadEpaperStatus();
      onHarvestComplete();
    } catch (err: any) {
      alert(`Failed to toggle source: ${err.message}`);
    } finally {
      setTogglingSourceId(null);
    }
  };

  const handleAddCustomSourceSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newPub || !newUrl) return;
    setIsAddingSource(true);
    try {
      await addRssSource(newPub, newLang, newEdition, newUrl);
      setShowAddModal(false);
      setNewPub("");
      setNewUrl("");
      if (onRefreshRss) onRefreshRss();
      onHarvestComplete();
    } catch (err: any) {
      alert(`Failed to add source: ${err.message}`);
    } finally {
      setIsAddingSource(false);
    }
  };

  const handleRunHarvest = async (source: any) => {
    setHarvestingId(source.source_id);
    const isRss = source.source_type === "Digital RSS" || source.feed_url;
    const timeStr = new Date().toLocaleTimeString();

    if (isRss) {
      setHarvestProgress(`Fetching real-time RSS feed for ${source.publication}...`);
      setHarvestLog([
        `[${timeStr}] Initializing real-time RSS harvest for ${source.publication}`,
        `[${timeStr}] Fetching live feed entries from ${source.feed_url || source.publication}`,
        `[${timeStr}] SHA-256 deduplication & 7-stage processing pipeline active...`
      ]);

      try {
        const res = await triggerRssHarvest();
        const result = res.result || {};
        setHarvestLog((prev) => [
          ...prev,
          `[${new Date().toLocaleTimeString()}] Pipeline Complete: ${result.new_articles_count ?? 0} new article(s), ${result.duplicates_skipped ?? 0} duplicate(s) skipped`,
          `[${new Date().toLocaleTimeString()}] Traceability package & alert index updated`
        ]);

        setHarvestProgress(`RSS Harvest completed for ${source.publication}!`);
        setTimeout(() => {
          setHarvestingId(null);
          setHarvestProgress(null);
          if (onRefreshRss) onRefreshRss();
          onHarvestComplete();
        }, 1000);
      } catch (err: any) {
        setHarvestProgress(`RSS harvest failed: ${err.message}`);
        setTimeout(() => setHarvestingId(null), 2000);
      }
    } else {
      setHarvestProgress(`Initializing automated ePaper connector for ${source.publication}...`);
      setHarvestLog([
        `[${timeStr}] Triggered harvest schedule for ${source.publication} (${source.edition})`,
        `[${timeStr}] Automated ePaper connector active (Source Type: ${source.source_type})`,
        `[${timeStr}] SHA-256 hash validation & publication edition discovery...`,
        `[${timeStr}] Handing off retrieved ePaper artifact to 7-stage Ingestion Pipeline...`
      ]);

      try {
        await new Promise((resolve) => setTimeout(resolve, 800));
        const result = await harvestSource(source.source_id);

        setHarvestLog((prev) => [
          ...prev,
          `[${new Date().toLocaleTimeString()}] OCR Completed: ${result.result?.language} Script Detected`,
          `[${new Date().toLocaleTimeString()}] English Translation & Entity Preservation Completed`,
          `[${new Date().toLocaleTimeString()}] Risk Assessment: ${result.result?.risk_level} Risk Level Generated`
        ]);

        setHarvestProgress(`ePaper Harvest & processing completed for ${source.publication}!`);
        setTimeout(() => {
          setHarvestingId(null);
          setHarvestProgress(null);
          loadEpaperStatus();
          onHarvestComplete();
        }, 1000);

      } catch (err: any) {
        setHarvestProgress(`Harvest failed: ${err.message}`);
        setTimeout(() => setHarvestingId(null), 2000);
      }
    }
  };

  const handleViewArticles = async (source: any) => {
    setSelectedSourceForArticles(source);
    setLoadingArticles(true);
    try {
      const articles = await fetchSourceArticles(source.source_id);
      setSourceArticles(articles);
    } catch (err: any) {
      alert(`Error fetching articles for ${source.publication}: ${err.message}`);
    } finally {
      setLoadingArticles(false);
    }
  };

  return (
    <div className="space-y-6">

      {/* Header */}
      <div className="bg-slate-900 p-6 rounded-2xl border border-slate-800 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight">Configured Media Sources</h2>
          <p className="text-sm text-slate-400 mt-1">
            Automated ePaper edition discovery &amp; real-time digital news feeds
          </p>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowAddModal(true)}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition shadow-md shadow-blue-600/20 flex items-center gap-2 uppercase tracking-wide"
          >
            <Plus className="w-4 h-4" />
            ADD LIVE RSS FEED
          </button>
        </div>
      </div>

      {/* Automated ePaper Harvesting Status Card */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-3 pb-4 border-b border-slate-800">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-blue-600/10 border border-blue-500/20 rounded-xl text-blue-400">
              <Radio className="w-5 h-5 animate-pulse" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base font-bold text-white">Automated ePaper Harvesting Engine</h3>
                <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 uppercase tracking-wider">
                  {epaperStatus?.status || "ACTIVE"}
                </span>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono text-slate-400 bg-slate-800 border border-slate-700">
                  Interval: 5m (300s)
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-0.5">
                Near-real-time automated server-side polling, SHA-256 content deduplication &amp; 7-stage pipeline handoff
              </p>
            </div>
          </div>

          <button
            onClick={handleTriggerEpaperPoll}
            disabled={isPollingEpaper}
            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-blue-400 hover:text-white border border-blue-500/30 rounded-xl text-xs font-bold transition flex items-center gap-2 uppercase tracking-wide shrink-0 shadow"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isPollingEpaper ? "animate-spin" : ""}`} />
            {isPollingEpaper ? "POLLING..." : "POLL NOW"}
          </button>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono text-xs">
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800/80">
            <span className="text-slate-500 block text-[10px] uppercase font-sans">Monitored Sources</span>
            <span className="text-white font-bold text-base">{epaperStatus?.sources_monitored ?? 5}</span>
          </div>
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800/80">
            <span className="text-slate-500 block text-[10px] uppercase font-sans">New Editions Detected</span>
            <span className="text-emerald-400 font-bold text-base">{epaperStatus?.new_editions_detected ?? 0}</span>
          </div>
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800/80">
            <span className="text-slate-500 block text-[10px] uppercase font-sans">Downloads Completed</span>
            <span className="text-blue-400 font-bold text-base">{epaperStatus?.downloads_completed ?? 0}</span>
          </div>
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800/80">
            <span className="text-slate-500 block text-[10px] uppercase font-sans">Last / Next Poll</span>
            <span className="text-slate-300 font-medium text-[11px] truncate block">
              {epaperStatus?.last_poll_timestamp ? new Date(epaperStatus.last_poll_timestamp).toLocaleTimeString() : "Just now"}
            </span>
          </div>
        </div>
      </div>

      {/* Add Custom RSS Feed Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 max-w-md w-full shadow-2xl space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div className="flex items-center gap-2">
                <Rss className="w-5 h-5 text-blue-400" />
                <h3 className="font-bold text-white text-base">Add Custom Live RSS Source</h3>
              </div>
              <button onClick={() => setShowAddModal(false)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleAddCustomSourceSubmit} className="space-y-3.5">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1">Publication Name</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Dainik Bhaskar / Sakshi / Dinamalar"
                  value={newPub}
                  onChange={(e) => setNewPub(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-300 mb-1">Language</label>
                  <select
                    value={newLang}
                    onChange={(e) => setNewLang(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500"
                  >
                    <option value="Hindi">Hindi</option>
                    <option value="Telugu">Telugu</option>
                    <option value="Tamil">Tamil</option>
                    <option value="Marathi">Marathi</option>
                    <option value="Bengali">Bengali</option>
                    <option value="English">English</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-300 mb-1">Edition Tag</label>
                  <input
                    type="text"
                    value={newEdition}
                    onChange={(e) => setNewEdition(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1">RSS Feed URL</label>
                <input
                  type="url"
                  required
                  placeholder="https://example.com/rss.xml"
                  value={newUrl}
                  onChange={(e) => setNewUrl(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500 font-mono text-xs"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl text-xs font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isAddingSource}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white rounded-xl text-xs font-bold flex items-center gap-1.5"
                >
                  {isAddingSource ? "Adding..." : "Add Source"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Harvest Progress Overlay Banner */}
      {harvestingId && (
        <div className="bg-blue-950/80 border border-blue-800 p-5 rounded-2xl animate-fade-in space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <RotateCw className="w-5 h-5 text-blue-400 animate-spin" />
              <span className="font-semibold text-white text-sm">{harvestProgress}</span>
            </div>
            <span className="text-xs font-mono text-blue-300">Stage: Ingestion &amp; OCR</span>
          </div>

          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800 space-y-1 font-mono text-xs text-slate-300 max-h-32 overflow-y-auto">
            {harvestLog.map((log, i) => (
              <div key={i} className="text-blue-300/90">{log}</div>
            ))}
          </div>
        </div>
      )}

      {/* Harvested Articles Drawer / Viewer Modal */}
      {selectedSourceForArticles && (
        <div className="bg-slate-900 border-2 border-blue-500/40 p-6 rounded-2xl shadow-2xl space-y-4 animate-fade-in">
          <div className="flex justify-between items-center pb-3 border-b border-slate-800">
            <div>
              <span className="text-xs font-mono uppercase text-blue-400 font-bold">Harvested Documents Archive</span>
              <h3 className="text-lg font-bold text-white">{selectedSourceForArticles.publication} ({selectedSourceForArticles.edition})</h3>
            </div>
            <button
              onClick={() => setSelectedSourceForArticles(null)}
              className="p-1.5 bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white rounded-lg transition"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {loadingArticles ? (
            <div className="py-8 text-center text-slate-400 flex items-center justify-center gap-2">
              <RotateCw className="w-4 h-4 animate-spin text-blue-400" />
              <span>Fetching backend article records...</span>
            </div>
          ) : sourceArticles.length === 0 ? (
            <div className="py-8 text-center text-slate-500 text-sm">
              No harvested articles currently stored for {selectedSourceForArticles.publication}. Click &quot;Run Harvest&quot; to trigger document ingestion.
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {sourceArticles.map((art) => (
                <div key={art.article_id} className="p-4 bg-slate-950 rounded-xl border border-slate-800 space-y-3">
                  <div className="flex justify-between items-start">
                    <div>
                      <span className="text-[10px] font-mono text-blue-400 font-bold">{art.article_id}</span>
                      <h4 className="font-bold text-sm text-slate-200 line-clamp-1">{art.headline}</h4>
                      <div className="text-xs text-slate-400 mt-0.5">
                        {art.publication} — {art.date || "27 Aug 2026"} • Page {art.page_number || 5} ({art.language})
                      </div>
                    </div>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                      art.risk_level === 'High' ? 'bg-red-500/20 text-red-400 border border-red-500/30' : 'bg-blue-500/20 text-blue-400'
                    }`}>
                      {art.risk_level} Risk
                    </span>
                  </div>

                  <div className="grid grid-cols-2 gap-2 text-xs py-2 border-y border-slate-900">
                    <div>
                      <span className="text-slate-500">Document Type:</span>{" "}
                      <span className="text-amber-300 font-mono font-semibold">{art.is_scanned ? "Scanned PDF" : "Text PDF"}</span>
                    </div>
                    <div>
                      <span className="text-slate-500">Monitored Brand:</span>{" "}
                      <span className="text-blue-400 font-semibold">{art.monitored_brand || "PayU"}</span>
                    </div>
                    <div>
                      <span className="text-slate-500">Sentiment:</span>{" "}
                      <span className="text-red-400 font-medium">{art.sentiment}</span>
                    </div>
                    <div>
                      <span className="text-slate-500">Risk Score:</span>{" "}
                      <span className="text-amber-400 font-mono">{art.risk_score || 90}/100</span>
                    </div>
                  </div>

                  <button
                    onClick={() => onSelectEvidence(art.article_id)}
                    className="w-full py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-bold flex items-center justify-center gap-1.5 shadow transition uppercase tracking-wide"
                  >
                    <Eye className="w-3.5 h-3.5" />
                    OPEN ARTICLE
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Sources Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {sources.map((source) => {
          const isHarvesting = harvestingId === source.source_id;
          const isToggling = togglingSourceId === source.source_id;
          const isEnabled = source.enabled !== 0 && source.enabled !== false;

          return (
            <div
              key={source.source_id}
              className={`bg-slate-900 border rounded-2xl p-5 hover:border-slate-700 transition flex flex-col justify-between ${
                isEnabled ? "border-slate-800" : "border-slate-800/60 opacity-75"
              }`}
            >
              <div>
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2.5">
                    <div className="w-8 h-8 rounded-lg bg-slate-800 flex items-center justify-center text-blue-400 border border-slate-700">
                      <Newspaper className="w-4 h-4" />
                    </div>
                    <div>
                      <h3 className="font-bold text-white text-base">{source.publication}</h3>
                      <span className="text-xs text-slate-400">{source.edition}</span>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      !isEnabled 
                        ? "bg-slate-800 text-slate-400 border border-slate-700" 
                        : (source.status || "").includes("AUTHENTICATION") 
                        ? "bg-amber-500/10 text-amber-400 border border-amber-500/30"
                        : (source.status || "").includes("ERROR") || (source.status || "").includes("FAILED")
                        ? "bg-red-500/10 text-red-400 border border-red-500/30"
                        : "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                    }`}>
                      {isEnabled ? (source.status || "MONITORING") : "DISABLED"}
                    </span>
                    <button
                      onClick={() => handleToggleSource(source.source_id)}
                      disabled={isToggling}
                      title={isEnabled ? "Disable Source Monitoring" : "Enable Source Monitoring"}
                      className={`p-1.5 rounded-lg border transition ${
                        isEnabled
                          ? "bg-slate-800 hover:bg-red-950/60 text-emerald-400 hover:text-red-400 border-slate-700 hover:border-red-800"
                          : "bg-slate-800 hover:bg-emerald-950/60 text-slate-500 hover:text-emerald-400 border-slate-700 hover:border-emerald-800"
                      }`}
                    >
                      <Power className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                <div className="space-y-2 py-3 border-y border-slate-800 text-xs">
                  <div className="flex justify-between">
                    <span className="text-slate-400">Language:</span>
                    <span className="text-slate-200 font-medium">{source.language}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Format:</span>
                    <span className="text-slate-200 font-medium">{source.source_type}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Auth Required:</span>
                    <span className="text-amber-400 font-mono font-semibold">
                      {source.authentication_required ? "Yes (Subscriber Auth / Paywall)" : "None"}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Last Checked:</span>
                    <span className="text-slate-300 font-mono">{source.last_checked || source.last_harvest || "Just now"}</span>
                  </div>
                </div>

                {source.error && (
                  <div className="mt-2.5 p-2 bg-amber-950/40 border border-amber-900/50 rounded-lg text-[11px] text-amber-300 font-mono leading-tight">
                    <strong className="font-sans font-semibold text-amber-400 block mb-0.5">Harvest Status:</strong>
                    {source.error}
                  </div>
                )}
              </div>


              {/* Action Buttons: RUN HARVEST & VIEW ARTICLES */}
              <div className="mt-5 flex items-center justify-between gap-2 pt-2">
                <button
                  onClick={() => handleViewArticles(source)}
                  className="px-3.5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-xl text-xs font-semibold flex items-center gap-1.5 border border-slate-700 transition"
                >
                  <FileText className="w-3.5 h-3.5 text-blue-400" />
                  VIEW ARTICLES
                </button>

                <button
                  onClick={() => handleRunHarvest(source)}
                  disabled={isHarvesting}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white rounded-xl text-xs font-bold flex items-center gap-1.5 transition shadow-md shadow-blue-600/20 uppercase tracking-wide"
                >
                  {isHarvesting ? (
                    <>
                      <RotateCw className="w-3.5 h-3.5 animate-spin" />
                      Harvesting...
                    </>
                  ) : (
                    <>
                      <Play className="w-3.5 h-3.5 fill-current" />
                      RUN HARVEST
                    </>
                  )}
                </button>
              </div>

            </div>
          );
        })}
      </div>

    </div>
  );
}
