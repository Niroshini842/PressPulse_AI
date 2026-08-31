"use client";

import React, { useState } from "react";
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
  X
} from "lucide-react";
import { harvestSource, fetchSourceArticles } from "@/lib/api";

interface SourcesTabProps {
  sources: any[];
  onHarvestComplete: () => void;
  onSelectEvidence: (articleOrAlertId: string) => void;
}

export function SourcesTab({ sources, onHarvestComplete, onSelectEvidence }: SourcesTabProps) {
  const [harvestingId, setHarvestingId] = useState<string | null>(null);
  const [harvestProgress, setHarvestProgress] = useState<string | null>(null);
  const [harvestLog, setHarvestLog] = useState<string[]>([]);

  // State for source articles drawer / viewer
  const [selectedSourceForArticles, setSelectedSourceForArticles] = useState<any | null>(null);
  const [sourceArticles, setSourceArticles] = useState<any[]>([]);
  const [loadingArticles, setLoadingArticles] = useState<boolean>(false);

  const handleRunHarvest = async (source: any) => {
    setHarvestingId(source.source_id);
    setHarvestProgress(`Initializing simulated harvest adapter for ${source.publication}...`);
    setHarvestLog([
      `[06:05:01 AM] Triggered harvest schedule for ${source.publication} (${source.edition})`,
      `[06:05:02 AM] Simulated ePaper source connector active (Source Type: ${source.source_type})`,
      `[06:05:04 AM] Retrieved page snapshots from local storage repository`,
      `[06:05:06 AM] Passing retrieved document to Ingestion Pipeline...`
    ]);

    try {
      await new Promise((resolve) => setTimeout(resolve, 900));
      const result = await harvestSource(source.source_id);
      
      setHarvestLog((prev) => [
        ...prev,
        `[06:05:08 AM] OCR Completed: ${result.result?.language} Script Detected`,
        `[06:05:09 AM] English Translation & Entity Preservation Completed`,
        `[06:05:10 AM] Risk Assessment: ${result.result?.risk_level} Risk Level Generated`
      ]);

      setHarvestProgress(`Harvest & processing completed for ${source.publication}!`);
      setTimeout(() => {
        setHarvestingId(null);
        setHarvestProgress(null);
        onHarvestComplete();
      }, 1000);

    } catch (err: any) {
      setHarvestProgress(`Harvest failed: ${err.message}`);
      setTimeout(() => setHarvestingId(null), 2000);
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
            Demo ePaper harvest adapters configured for automated daily publication ingestion
          </p>
        </div>

        {/* Informational Badge for Simulated Adapters */}
        <div className="flex items-center gap-2">
          <span className="text-xs text-blue-300 bg-blue-500/10 border border-blue-500/30 px-3.5 py-1.5 rounded-xl flex items-center gap-2 font-medium">
            <Info className="w-4 h-4 text-blue-400 shrink-0" />
            Simulated Harvest Adapters (Local Files)
          </span>
        </div>
      </div>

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
          return (
            <div 
              key={source.source_id}
              className="bg-slate-900 border border-slate-800 rounded-2xl p-5 hover:border-slate-700 transition flex flex-col justify-between"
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

                  <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                    source.enabled ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20" : "bg-slate-800 text-slate-400"
                  }`}>
                    {source.status}
                  </span>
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
                    <span className="text-slate-300 font-mono">
                      {source.authentication_required ? "Yes (OAuth)" : "None"}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Last Harvest:</span>
                    <span className="text-slate-300 font-mono">{source.last_harvest || "Today 06:05 AM"}</span>
                  </div>
                </div>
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
