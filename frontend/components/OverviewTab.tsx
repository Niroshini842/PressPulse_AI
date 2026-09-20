"use client";

import React, { useState } from "react";
import {
  Newspaper,
  FileText,
  Languages,
  AlertTriangle,
  ShieldAlert,
  ArrowRight,
  Filter,
  CheckCircle2,
  ExternalLink,
  Sparkles,
  ChevronRight,
  Rss,
  RefreshCw,
  RotateCw,
  Radio
} from "lucide-react";
import { triggerRssHarvest, fetchLiveFeedItems } from "@/lib/api";

interface OverviewTabProps {
  summary: any;
  rssStatus?: any;
  onSelectEvidence: (articleOrAlertId: string) => void;
  onNavigateTab: (tab: string) => void;
  onRefreshData?: () => void;
  onRefreshRss?: () => void;
  realtimeConnected?: boolean;
}

export function OverviewTab({
  summary,
  rssStatus,
  onSelectEvidence,
  onNavigateTab,
  onRefreshData,
  onRefreshRss,
  realtimeConnected = false
}: OverviewTabProps) {
  const [selectedLanguage, setSelectedLanguage] = useState<string>("all");
  const [selectedRisk, setSelectedRisk] = useState<string>("all");

  const [isHarvestingRss, setIsHarvestingRss] = useState<boolean>(false);
  const [rssHarvestMessage, setRssHarvestMessage] = useState<string | null>(null);
  const [rssHarvestStatus, setRssHarvestStatus] = useState<"loading" | "success" | "error" | null>(null);
  const [liveFeedItems, setLiveFeedItems] = useState<any[]>([]);

  React.useEffect(() => {
    const loadLiveFeed = async () => {
      try {
        const items = await fetchLiveFeedItems(15);
        setLiveFeedItems(items);
      } catch (e) {}
    };
    loadLiveFeed();
    const interval = setInterval(loadLiveFeed, 10000);
    return () => clearInterval(interval);
  }, []);


  const handleRssHarvestTrigger = async () => {
    if (isHarvestingRss) return;
    setIsHarvestingRss(true);
    setRssHarvestMessage("Fetching and processing real-time digital RSS feeds...");
    setRssHarvestStatus("loading");

    try {
      const res = await triggerRssHarvest();
      const result = res.result || {};
      const newArticles = result.new_articles_count ?? 0;
      const dups = result.duplicates_skipped ?? 0;
      const failed = result.failed_sources_count ?? 0;

      let msg = `RSS harvest complete! ${newArticles} new article(s) ingested, ${dups} duplicate(s) skipped.`;
      if (failed > 0) {
        msg += ` (${failed} source feed(s) failed/unavailable)`;
      }

      setRssHarvestMessage(msg);
      setRssHarvestStatus("success");

      if (onRefreshRss) onRefreshRss();
      if (onRefreshData) onRefreshData();
    } catch (err: any) {
      setRssHarvestMessage("Unable to complete RSS harvest. Please try again.");
      setRssHarvestStatus("error");
    } finally {
      setIsHarvestingRss(false);
    }
  };

  const kpis = summary?.kpis || {
    sources_monitored: 5,
    documents_processed: 3,
    regional_articles: 2,
    active_alerts: 2,
    high_risk_alerts: 2
  };

  const kpiCards = [
    { title: "SOURCES MONITORED", value: kpis.sources_monitored, icon: Newspaper, color: "text-blue-400", bg: "bg-blue-500/10 border-blue-500/20" },
    { title: "DOCUMENTS PROCESSED", value: kpis.documents_processed, icon: FileText, color: "text-indigo-400", bg: "bg-indigo-500/10 border-indigo-500/20" },
    { title: "REGIONAL ARTICLES", value: kpis.regional_articles, icon: Languages, color: "text-purple-400", bg: "bg-purple-500/10 border-purple-500/20" },
    { title: "ACTIVE ALERTS", value: kpis.active_alerts, icon: AlertTriangle, color: "text-amber-400", bg: "bg-amber-500/10 border-amber-500/20" },
    { title: "HIGH-RISK ALERTS", value: kpis.high_risk_alerts, icon: ShieldAlert, color: "text-red-400", bg: "bg-red-500/10 border-red-500/20" },
  ];

  const pipelineStages = [
    { name: "INGEST", desc: "ePaper PDF / Bureau Email" },
    { name: "OCR", desc: "Regional Script Extraction" },
    { name: "LANGUAGE", desc: "Devanagari / Dravidian Classifier" },
    { name: "TRANSLATE", desc: "Entity-Preserved English" },
    { name: "ANALYZE", desc: "Brand Risk & Sentiment" },
    { name: "ALERT", desc: "Automated Escalation" },
    { name: "EVIDENCE", desc: "Full Audit Traceability" },
  ];

  const alerts = summary?.recent_alerts || [];

  // Find top priority high-risk alert for prominent highlight card
  const priorityAlert = alerts.find((a: any) => a.risk === "High") || alerts[0];

  const filteredAlerts = alerts.filter((a: any) => {
    if (selectedLanguage !== "all" && a.language !== selectedLanguage) return false;
    if (selectedRisk !== "all" && a.risk !== selectedRisk) return false;
    return true;
  });

  return (
    <div className="space-y-6">

      {/* REAL-TIME BREAKING NEWS TICKER */}
      <div className="bg-slate-900 border border-blue-500/30 rounded-xl p-2.5 flex items-center gap-3 overflow-hidden shadow-lg">
        <div className="flex items-center gap-1.5 shrink-0 bg-blue-600/20 text-blue-400 border border-blue-500/30 px-3 py-1 rounded-lg text-xs font-mono font-bold uppercase tracking-wider">
          <span className="w-2 h-2 rounded-full bg-blue-400 animate-ping"></span>
          BREAKING STREAM
        </div>
        <div className="flex-1 overflow-hidden relative">
          <div className="flex items-center gap-6 whitespace-nowrap text-xs font-medium text-slate-300 animate-marquee">
            {liveFeedItems.length > 0 ? (
              liveFeedItems.map((item, idx) => (
                <button
                  key={idx}
                  onClick={() => item.article_id && onSelectEvidence(item.article_id)}
                  className="inline-flex items-center gap-2 hover:text-blue-400 transition"
                >
                  <span className="font-bold text-slate-400">[{item.publication}]</span>
                  <span>{item.title}</span>
                  {item.risk_level && (
                    <span className={`px-1.5 py-0.2 rounded text-[10px] font-bold ${
                      item.risk_level === "High" ? "bg-red-500/20 text-red-400 border border-red-500/30" : "bg-blue-500/20 text-blue-300"
                    }`}>
                      {item.risk_level}
                    </span>
                  )}
                  <span className="text-slate-600 ml-4">•</span>
                </button>
              ))
            ) : (
              <span className="text-slate-500 italic">Listening for live real-time media ingestion events...</span>
            )}
          </div>
        </div>
      </div>

      {/* Top Hero Banner */}
      <div className="bg-slate-900 p-6 rounded-2xl border border-slate-800 shadow-xl flex flex-col lg:flex-row justify-between items-start lg:items-center gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono font-bold uppercase tracking-widest text-blue-400">PRESSPULSE AI</span>
            <span className="text-slate-600">•</span>
            <span className="text-xs font-semibold text-slate-300">Regional Media Intelligence</span>
          </div>
          <h1 className="text-2xl font-bold text-white tracking-tight mt-1">Automated Regional Print &amp; ePaper Monitoring</h1>
          <p className="text-slate-400 text-xs sm:text-sm mt-1 max-w-3xl">
            Automated monitoring, translation and risk intelligence for regional print media. Monitored Brand: <span className="text-blue-400 font-bold">PayU</span>
          </p>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <button
            onClick={() => onNavigateTab("sources")}
            className="px-4 py-2.5 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition shadow-md shadow-blue-600/20 flex items-center gap-2 uppercase tracking-wide"
          >
            RUN SOURCE HARVEST
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3.5">
        {kpiCards.map((card, idx) => {
          const Icon = card.icon;
          return (
            <div key={idx} className={`p-4 rounded-xl border ${card.bg} transition-all duration-150`}>
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-mono font-bold tracking-wider text-slate-400">{card.title}</span>
                <Icon className={`w-4 h-4 ${card.color}`} />
              </div>
              <div className="mt-2 text-2xl font-extrabold text-white tracking-tight">{card.value}</div>
            </div>
          );
        })}
      </div>

      {/* REAL-TIME DIGITAL NEWS INGESTION Card */}
      <div className="bg-slate-900 rounded-2xl border border-slate-800 p-5 shadow-lg space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800/80 pb-3">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400">
              <Rss className="w-4 h-4" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-sm font-bold uppercase tracking-wider text-white">REAL-TIME DIGITAL NEWS INGESTION</h2>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 flex items-center gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                  {realtimeConnected ? "LIVE STREAM ACTIVE" : "POLLING FALLBACK"}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-0.5">
                Continuous background RSS ingestion, deduplication &amp; 7-stage AI intelligence processing
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 self-start sm:self-auto">
            <button
              onClick={handleRssHarvestTrigger}
              disabled={isHarvestingRss}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white rounded-xl text-xs font-bold transition shadow-md shadow-blue-600/20 flex items-center gap-2 uppercase tracking-wide"
            >
              {isHarvestingRss ? (
                <>
                  <RotateCw className="w-3.5 h-3.5 animate-spin" />
                  HARVESTING...
                </>
              ) : (
                <>
                  <RefreshCw className="w-3.5 h-3.5" />
                  HARVEST NOW
                </>
              )}
            </button>
          </div>
        </div>

        {/* Harvest Result / Error Banner */}
        {rssHarvestMessage && (
          <div className={`p-3.5 rounded-xl border text-xs font-medium flex items-center justify-between ${
            rssHarvestStatus === "error"
              ? "bg-red-950/70 border-red-800 text-red-300"
              : "bg-emerald-950/70 border-emerald-800 text-emerald-300"
          }`}>
            <div className="flex items-center gap-2">
              {rssHarvestStatus === "error" ? (
                <AlertTriangle className="w-4 h-4 text-red-400 shrink-0" />
              ) : (
                <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
              )}
              <span>{rssHarvestMessage}</span>
            </div>
            <button onClick={() => setRssHarvestMessage(null)} className="text-slate-400 hover:text-white font-bold">
              &times;
            </button>
          </div>
        )}

        {/* RSS Metrics Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800/80">
            <div className="text-[10px] font-mono text-slate-400 uppercase tracking-wider">CONFIGURED FEEDS</div>
            <div className="text-lg font-bold text-white mt-1">{rssStatus?.active_rss_sources ?? 3} Active Feeds</div>
            <div className="text-[10px] text-slate-500 mt-0.5">The Hindu, TOI, NDTV</div>
          </div>

          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800/80">
            <div className="text-[10px] font-mono text-slate-400 uppercase tracking-wider">TOTAL RSS ARTICLES</div>
            <div className="text-lg font-bold text-blue-400 mt-1">{rssStatus?.total_rss_articles ?? 0} Processed</div>
            <div className="text-[10px] text-slate-500 mt-0.5">7-Stage Pipeline</div>
          </div>

          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800/80">
            <div className="text-[10px] font-mono text-slate-400 uppercase tracking-wider">DUPLICATES SKIPPED</div>
            <div className="text-lg font-bold text-purple-400 mt-1">{rssStatus?.last_harvest_log?.duplicates_skipped ?? 0} Skipped</div>
            <div className="text-[10px] text-slate-500 mt-0.5">SHA-256 Fingerprinted</div>
          </div>

          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800/80">
            <div className="text-[10px] font-mono text-slate-400 uppercase tracking-wider">LAST HARVEST TIME</div>
            <div className="text-xs font-mono font-semibold text-slate-200 mt-1.5 truncate">
              {rssStatus?.last_harvest_log?.timestamp ? new Date(rssStatus.last_harvest_log.timestamp).toLocaleTimeString() : "Just now"}
            </div>
            <div className="text-[10px] text-slate-500 mt-0.5">
              {rssStatus?.last_harvest_log?.failed_sources_count ? `${rssStatus.last_harvest_log.failed_sources_count} Failed` : "All Feeds Healthy"}
            </div>
          </div>
        </div>
      </div>

      {/* UNIFIED AI PROCESSING PIPELINE Card */}
      <div className="bg-slate-900 rounded-2xl border border-slate-800 p-5 shadow-lg space-y-4">
        <div className="flex items-center justify-between border-b border-slate-800/80 pb-3">
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-blue-400" />
            <h2 className="text-sm font-bold uppercase tracking-wider text-white">UNIFIED AI PROCESSING PIPELINE</h2>
          </div>
          <span className="text-[11px] font-mono text-emerald-400 flex items-center gap-1.5 font-semibold">
            <CheckCircle2 className="w-3.5 h-3.5" />
            Active &amp; Operational
          </span>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2.5">
          {pipelineStages.map((stage, idx) => (
            <div key={idx} className="bg-slate-950 p-3 rounded-xl border border-slate-800/80 flex flex-col justify-between space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-mono text-blue-400 font-bold">0{idx + 1}</span>
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              </div>
              <div>
                <div className="font-bold text-xs text-white">{stage.name}</div>
                <div className="text-[10px] text-slate-400 mt-0.5 leading-tight">{stage.desc}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Priority Alert & Recent Alerts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Left 2 Cols: Priority Highlight & Recent Alerts */}
        <div className="lg:col-span-2 space-y-5">

          {/* PROMINENT PRIORITY ALERT BANNER */}
          {priorityAlert && (
            <div className="bg-gradient-to-r from-red-950/70 via-slate-900 to-slate-900 border-2 border-red-500/40 rounded-2xl p-5 shadow-xl space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="px-2.5 py-0.5 rounded text-[11px] font-extrabold uppercase bg-red-500 text-white shadow-sm">
                    {priorityAlert.risk} RISK ALERT
                  </span>
                  <span className="text-xs font-mono text-slate-300 font-semibold">
                    Monitored Brand: <strong className="text-blue-400">{priorityAlert.brand}</strong>
                  </span>
                </div>
                <span className="text-[11px] font-mono text-slate-400">
                  Risk Score: <strong className="text-red-400 font-bold text-sm">{priorityAlert.score || 90}/100</strong>
                </span>
              </div>

              <div>
                <h3 className="text-base font-bold text-white leading-snug">
                  {priorityAlert.headline || `High-Risk Incident detected in ${priorityAlert.publication} regarding ${priorityAlert.brand}`}
                </h3>
                <p className="text-xs text-slate-300 mt-1">
                  Source: <strong className="text-slate-100">{priorityAlert.publication}</strong> • Page {priorityAlert.page} ({priorityAlert.language}) • Sentiment: <span className="text-red-400 font-bold">{priorityAlert.sentiment}</span>
                </p>
              </div>

              <div className="pt-2 flex justify-between items-center">
                <span className="text-[11px] font-mono text-slate-400">ID: {priorityAlert.alert_id}</span>
                <button
                  onClick={() => onSelectEvidence(priorityAlert.article_id || priorityAlert.evidence_id)}
                  className="px-4 py-2 bg-red-600 hover:bg-red-500 text-white rounded-xl text-xs font-bold flex items-center gap-1.5 shadow-md shadow-red-600/30 transition uppercase tracking-wide"
                >
                  <ExternalLink className="w-3.5 h-3.5" />
                  VIEW EVIDENCE
                </button>
              </div>
            </div>
          )}

          {/* Recent Alerts List */}
          <div className="bg-slate-900 rounded-2xl border border-slate-800 p-5 shadow-lg space-y-4">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
              <div>
                <h3 className="text-sm font-bold uppercase tracking-wider text-white">Recent Media Alerts</h3>
                <p className="text-xs text-slate-400">Automated regional news escalations</p>
              </div>

              {/* Filters */}
              <div className="flex items-center gap-2 bg-slate-950 p-1 rounded-lg border border-slate-800 text-xs">
                <Filter className="w-3.5 h-3.5 text-slate-400 ml-1.5" />
                <select
                  value={selectedLanguage}
                  onChange={(e) => setSelectedLanguage(e.target.value)}
                  className="bg-transparent text-slate-300 focus:outline-none py-1 pr-2 font-medium"
                >
                  <option value="all">All Languages</option>
                  <option value="Hindi">Hindi</option>
                  <option value="Telugu">Telugu</option>
                  <option value="Tamil">Tamil</option>
                  <option value="English">English</option>
                </select>

                <select
                  value={selectedRisk}
                  onChange={(e) => setSelectedRisk(e.target.value)}
                  className="bg-transparent text-slate-300 focus:outline-none py-1 pr-2 border-l border-slate-800 font-medium"
                >
                  <option value="all">All Risk Levels</option>
                  <option value="High">High Risk</option>
                  <option value="Medium">Medium Risk</option>
                  <option value="Low">Low Risk</option>
                </select>
              </div>
            </div>

            {/* Alert Items */}
            <div className="space-y-2.5">
              {filteredAlerts.length === 0 ? (
                <div className="p-6 text-center text-slate-500 text-xs">No alerts match the selected filter criteria.</div>
              ) : (
                filteredAlerts.map((alert: any) => (
                  <div
                    key={alert.alert_id}
                    className="p-3.5 bg-slate-950 rounded-xl border border-slate-800 hover:border-slate-700 transition flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3"
                  >
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                          alert.risk === 'High'
                            ? 'bg-red-500/20 text-red-400 border border-red-500/30'
                            : alert.risk === 'Medium'
                            ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                            : 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
                        }`}>
                          {alert.risk} Risk ({alert.score}/100)
                        </span>

                        <span className="text-xs text-slate-400 font-medium">
                          {alert.publication} • Page {alert.page} ({alert.language})
                        </span>
                      </div>

                      <div className="text-xs font-semibold text-slate-200 line-clamp-1">
                        {alert.headline || `Alert on brand ${alert.brand} in ${alert.publication}`}
                      </div>
                    </div>

                    <button
                      onClick={() => onSelectEvidence(alert.article_id || alert.evidence_id)}
                      className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-blue-400 rounded-lg text-xs font-semibold flex items-center gap-1 border border-slate-700 transition shrink-0"
                    >
                      <ExternalLink className="w-3.5 h-3.5" />
                      View Evidence
                    </button>
                  </div>
                ))
              )}
            </div>

            <div className="pt-2 border-t border-slate-800/80 flex justify-between items-center text-xs text-slate-400">
              <span>Showing {filteredAlerts.length} alerts</span>
              <button onClick={() => onNavigateTab("alerts")} className="text-blue-400 font-semibold hover:underline flex items-center gap-1">
                View All Alerts <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>

        </div>

        {/* Right 1 Col: Regional Coverage & Impact Stats */}
        <div className="space-y-5">

          <div className="bg-slate-900 rounded-2xl border border-slate-800 p-5 shadow-lg space-y-4">
            <div>
              <h3 className="text-sm font-bold uppercase tracking-wider text-white">Regional Coverage</h3>
              <p className="text-xs text-slate-400 mt-0.5">Multi-language print monitoring stats</p>
            </div>

            <div className="space-y-3.5">
              {[
                { lang: "Hindi (Devanagari)", count: 1, percent: 33, color: "bg-red-500" },
                { lang: "Telugu (Dravidian)", count: 1, percent: 33, color: "bg-amber-500" },
                { lang: "Tamil (Bureau Clipping)", count: 1, percent: 33, color: "bg-purple-500" },
                { lang: "English (National)", count: 1, percent: 33, color: "bg-blue-500" },
              ].map((item, idx) => (
                <div key={idx} className="space-y-1">
                  <div className="flex justify-between text-xs font-medium">
                    <span className="text-slate-300">{item.lang}</span>
                    <span className="text-slate-400 font-mono">{item.count} Document</span>
                  </div>
                  <div className="w-full bg-slate-950 h-2 rounded-full overflow-hidden border border-slate-800">
                    <div className={`h-full ${item.color}`} style={{ width: `${item.percent}%` }}></div>
                  </div>
                </div>
              ))}
            </div>
          </div>

        </div>

      </div>

    </div>
  );
}
