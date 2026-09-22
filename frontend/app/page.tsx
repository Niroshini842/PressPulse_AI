"use client";

import React, { useState, useEffect } from "react";
import { Navbar } from "@/components/Navbar";
import { OverviewTab } from "@/components/OverviewTab";
import { SourcesTab } from "@/components/SourcesTab";
import { ProcessingTab } from "@/components/ProcessingTab";
import { EmailInboxTab } from "@/components/EmailInboxTab";
import { AlertsTab } from "@/components/AlertsTab";
import { EvidenceView } from "@/components/EvidenceView";
import { EPaperSearchView } from "@/components/EPaperSearchView";
import { 
  fetchSummary, 
  fetchSources, 
  fetchAlerts, 
  fetchEmailInbox, 
  fetchProcessingJobs,
  fetchRssStatus,
  getRealtimeEventsUrl
} from "@/lib/api";

export default function Home() {
  const [activeTab, setActiveTab] = useState<string>("overview");
  const [selectedEvidenceId, setSelectedEvidenceId] = useState<string | null>(null);

  const [summary, setSummary] = useState<any>(null);
  const [sources, setSources] = useState<any[]>([]);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [emails, setEmails] = useState<any[]>([]);
  const [jobs, setJobs] = useState<any[]>([]);
  const [rssStatus, setRssStatus] = useState<any>(null);
  const [realtimeConnected, setRealtimeConnected] = useState(false);

  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const loadRssData = async () => {
    try {
      const statusRes = await fetchRssStatus();
      setRssStatus(statusRes);
    } catch (err: any) {
      console.warn("RSS status sync warning:", err.message);
    }
  };

  const loadAllData = async () => {
    try {
      const [sumRes, srcRes, altRes, emlRes, jobRes] = await Promise.all([
        fetchSummary(),
        fetchSources(),
        fetchAlerts(),
        fetchEmailInbox(),
        fetchProcessingJobs()
      ]);

      setSummary(sumRes);
      setSources(srcRes);
      setAlerts(altRes);
      setEmails(emlRes);
      setJobs(jobRes);
      setError(null);
    } catch (err: any) {
      console.error("Error loading application data:", err);
      setError(err.message || "Failed to communicate with backend server at http://localhost:8000");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAllData();
    loadRssData();

    const events = new EventSource(getRealtimeEventsUrl());

    let refreshTimeout: NodeJS.Timeout | null = null;
    const refreshFromEvent = () => {
      if (refreshTimeout) clearTimeout(refreshTimeout);
      refreshTimeout = setTimeout(() => {
        loadAllData();
        loadRssData();
      }, 500);
    };

    events.onopen = () => setRealtimeConnected(true);
    events.onerror = () => setRealtimeConnected(false);
    events.addEventListener("processing", refreshFromEvent);
    events.addEventListener("rss", refreshFromEvent);

    const mainInterval = setInterval(loadAllData, 15000); // Periodic 15s sync
    const rssInterval = setInterval(loadRssData, 30000);  // Lightweight 30s RSS status polling

    return () => {
      if (refreshTimeout) clearTimeout(refreshTimeout);
      clearInterval(mainInterval);
      clearInterval(rssInterval);
      events.close();
    };
  }, []);

  const handleSelectEvidence = (id: string) => {
    setSelectedEvidenceId(id);
    setActiveTab("evidence");
  };

  const activeAlertsCount = alerts.filter((a) => a.status !== "Resolved").length;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans antialiased">
      
      {/* Navigation Header */}
      <Navbar 
        activeTab={activeTab} 
        setActiveTab={(tab) => {
          setActiveTab(tab);
          if (tab !== "evidence") setSelectedEvidenceId(null);
        }}
        activeAlertsCount={activeAlertsCount}
        onResetDemo={loadAllData}
      />

      {/* Main Container */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        
        {/* Backend Connectivity Error Alert */}
        {error && (
          <div className="mb-6 p-4 rounded-xl bg-red-950/80 border border-red-800 text-red-300 text-sm flex items-center justify-between">
            <div>
              <strong className="font-semibold">Backend Connection Issue:</strong> {error}
              <div className="text-xs text-red-400 mt-0.5">Please ensure the FastAPI server is running on <code>http://localhost:8000</code>.</div>
            </div>
            <button 
              onClick={loadAllData} 
              className="px-3 py-1.5 bg-red-800 hover:bg-red-700 text-white rounded-lg text-xs font-semibold"
            >
              Retry
            </button>
          </div>
        )}

        {/* Dynamic Tab Content */}
        {activeTab === "overview" && (
          <OverviewTab 
            summary={summary} 
            rssStatus={rssStatus}
            realtimeConnected={realtimeConnected}
            onSelectEvidence={handleSelectEvidence}
            onNavigateTab={setActiveTab}
            onRefreshData={loadAllData}
            onRefreshRss={loadRssData}
          />
        )}

        {activeTab === "sources" && (
          <SourcesTab 
            sources={sources} 
            rssStatus={rssStatus}
            onHarvestComplete={loadAllData}
            onRefreshRss={loadRssData}
            onSelectEvidence={handleSelectEvidence}
          />
        )}

        {activeTab === "epaper-search" && (
          <EPaperSearchView 
            onSelectArticle={handleSelectEvidence}
          />
        )}

        {activeTab === "processing" && (
          <ProcessingTab 
            jobs={jobs} 
            onSelectEvidence={handleSelectEvidence}
          />
        )}

        {activeTab === "email" && (
          <EmailInboxTab 
            emails={emails} 
            onEmailProcessed={loadAllData}
            onSelectEvidence={handleSelectEvidence}
          />
        )}

        {activeTab === "alerts" && (
          <AlertsTab 
            alerts={alerts} 
            onAlertStatusChanged={loadAllData}
            onSelectEvidence={handleSelectEvidence}
          />
        )}

        {activeTab === "evidence" && (
          <EvidenceView 
            articleOrAlertId={selectedEvidenceId || alerts[0]?.article_id || jobs[0]?.document_id || "ART-1"}
            onBack={() => setActiveTab("overview")}
            onNavigateToAlerts={() => setActiveTab("alerts")}
          />
        )}

      </main>

      {/* Footer */}
      <footer className="border-t border-slate-900 py-6 mt-12 bg-slate-950 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row justify-between items-center gap-2">
          <div>PressPulse AI — Print & Regional Media Automation Platform</div>
          <div>Enterprise Edition • Local SQLite Audit Store • Entity Preservation Engine</div>
        </div>
      </footer>

    </div>
  );
}
