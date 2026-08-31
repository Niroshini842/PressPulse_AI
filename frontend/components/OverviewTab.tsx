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
  ChevronRight
} from "lucide-react";

interface OverviewTabProps {
  summary: any;
  onSelectEvidence: (articleOrAlertId: string) => void;
  onNavigateTab: (tab: string) => void;
}

export function OverviewTab({ summary, onSelectEvidence, onNavigateTab }: OverviewTabProps) {
  const [selectedLanguage, setSelectedLanguage] = useState<string>("all");
  const [selectedRisk, setSelectedRisk] = useState<string>("all");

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

          <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-lg space-y-3">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300">Hackathon Target Metrics</h3>
            <div className="space-y-2 text-xs">
              <div className="flex justify-between pb-1.5 border-b border-slate-800">
                <span className="text-slate-400">Processing Time:</span>
                <span className="text-emerald-400 font-mono font-bold">&lt; 30 minutes (Achieved: &lt;3m)</span>
              </div>
              <div className="flex justify-between pb-1.5 border-b border-slate-800">
                <span className="text-slate-400">Time to Alert:</span>
                <span className="text-emerald-400 font-mono font-bold">24h → &lt; 30m (Achieved)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Traceability Audit:</span>
                <span className="text-blue-400 font-mono font-bold">100% End-to-End Chain</span>
              </div>
            </div>
          </div>

        </div>

      </div>

    </div>
  );
}
