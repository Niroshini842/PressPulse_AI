"use client";

import React, { useState } from "react";
import {
  Cpu,
  CheckCircle2,
  Clock,
  FileText,
  ChevronRight,
  AlertTriangle,
  Eye,
  Check
} from "lucide-react";

interface ProcessingTabProps {
  jobs: any[];
  onSelectEvidence: (articleOrAlertId: string) => void;
}

export function ProcessingTab({ jobs, onSelectEvidence }: ProcessingTabProps) {
  const [selectedJobId, setSelectedJobId] = useState<string | null>(jobs[0]?.document_id || null);

  const selectedJob = jobs.find((j) => j.document_id === selectedJobId) || jobs[0];

  const stagesList = [
    { key: "Ingest", title: "Document Ingested", desc: "PDF / Image registered & hashed" },
    { key: "Page Extraction", title: "PDF Classification", desc: "Text PDF vs Scanned PDF -> OCR required" },
    { key: "OCR", title: "Regional OCR", desc: "High-accuracy text & page layout extraction" },
    { key: "Language Detection", title: "Language Detection", desc: "Hindi / Telugu / Tamil / English script classifier" },
    { key: "Translation", title: "Entity-Preserving Translation", desc: "Regional to English with PayU & RBI preservation" },
    { key: "Analysis", title: "Brand & Risk Intelligence", desc: "Sentiment & risk score evaluation" },
    { key: "Alert Generation", title: "Alert & Evidence Chain", desc: "High-priority crisis alert escalation" },
  ];

  return (
    <div className="space-y-6">

      {/* Header */}
      <div className="bg-slate-900 p-6 rounded-2xl border border-slate-800 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight">Processing Pipeline Monitor</h2>
          <p className="text-sm text-slate-400 mt-1">
            Real-time execution status of document classification, OCR, translation, and analysis jobs
          </p>
        </div>
        <div className="flex items-center gap-2 bg-slate-950 px-3 py-1.5 rounded-xl border border-slate-800">
          <Cpu className="w-4 h-4 text-blue-400 animate-pulse" />
          <span className="text-xs text-slate-300 font-mono">Active Jobs: {jobs.length}</span>
        </div>
      </div>

      {/* Main Grid: Jobs List & Interactive Stage Inspector */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Left Column: Jobs List (1 Col) */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4 space-y-3">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-400 px-2">Completed & Active Jobs</h3>

          <div className="space-y-2">
            {jobs.map((job) => {
              const isSelected = job.document_id === selectedJobId;
              return (
                <div
                  key={job.document_id}
                  onClick={() => setSelectedJobId(job.document_id)}
                  className={`p-4 rounded-xl border cursor-pointer transition flex items-center justify-between ${
                    isSelected
                      ? "bg-slate-800 border-blue-500/50 shadow-md"
                      : "bg-slate-950/60 border-slate-800 hover:border-slate-700"
                  }`}
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="font-semibold text-sm text-white">{job.publication}</span>
                      <span className={`px-2 py-0.2 rounded text-[10px] font-mono ${
                        job.source_type === "Digital RSS Feed"
                          ? "bg-purple-500/10 text-purple-400 border border-purple-500/20"
                          : job.is_scanned
                            ? "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                            : "bg-blue-500/10 text-blue-400 border border-blue-500/20"
                      }`}>
                        {job.source_type === "Digital RSS Feed"
                          ? "Digital RSS Feed"
                          : job.is_scanned
                            ? "Scanned PDF → OCR"
                            : "Text PDF"}
                      </span>
                    </div>

                    <div className="text-xs text-slate-400 font-mono">
                      {job.document_id} • {job.filename}
                    </div>
                  </div>

                  <ChevronRight className={`w-4 h-4 ${isSelected ? "text-blue-400" : "text-slate-600"}`} />
                </div>
              );
            })}
          </div>
        </div>

        {/* Right Column: Stage Pipeline Inspector (2 Cols) */}
        <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-6">
          {selectedJob ? (
            <>
              {/* Job Header with OPEN ARTICLE action */}
              <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-slate-800">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono text-blue-400 bg-blue-500/10 px-2 py-0.5 rounded border border-blue-500/20">
                      {selectedJob.document_id}
                    </span>
                    <h3 className="text-lg font-bold text-white">{selectedJob.publication}</h3>
                  </div>
                  <p className="text-xs text-slate-400 mt-1">
                    Ingested on {new Date(selectedJob.ingestion_timestamp).toLocaleString()} • {selectedJob.source_type}
                  </p>
                </div>

                <button
                  onClick={() => onSelectEvidence(selectedJob.article_id || selectedJob.document_id)}
                  className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-extrabold flex items-center gap-2 shadow-md transition uppercase tracking-wider"
                >
                  <Eye className="w-4 h-4" />
                  OPEN ARTICLE
                </button>
              </div>

              {/* PDF Type Detection Box */}
              <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <FileText className="w-5 h-5 text-indigo-400" />
                  <div>
                    <div className="text-xs font-semibold text-slate-300">Document &amp; Ingestion Classifier</div>
                    <div className="text-xs text-slate-400 font-mono mt-0.5">
                      {selectedJob.source_type === "Digital RSS Feed"
                        ? "Digital News RSS Feed detected → Digital Text Extraction"
                        : selectedJob.is_scanned
                          ? "Scanned PDF / Image detected → Regional OCR Pipeline"
                          : "Searchable Text PDF detected → Direct Text Extraction"}
                    </div>
                  </div>
                </div>
                <span className="px-2.5 py-1 rounded text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                  Verified
                </span>
              </div>

              {/* Stages Stepper */}
              <div className="space-y-4">
                <h4 className="text-sm font-semibold text-white">Pipeline Execution Steps</h4>

                <div className="relative space-y-3 before:absolute before:left-3.5 before:top-3 before:bottom-3 before:w-0.5 before:bg-slate-800">
                  {stagesList.map((stg, i) => {
                    const loggedEvent = (selectedJob.events || []).find((e: any) => e.stage === stg.key);
                    const isDone = !!loggedEvent;

                    let stageDisplayTitle = stg.title;
                    if (stg.key === "OCR") {
                      if (selectedJob.source_type === "Digital RSS Feed") {
                        stageDisplayTitle = "Digital Text Extraction";
                      } else if (!selectedJob.is_scanned) {
                        stageDisplayTitle = "Direct Text Extraction";
                      } else {
                        stageDisplayTitle = "Regional OCR";
                      }
                    }

                    return (
                      <div key={i} className="relative flex items-start gap-4 pl-1">
                        <div className={`w-7 h-7 rounded-full flex items-center justify-center shrink-0 z-10 text-xs font-bold ${
                          isDone
                            ? "bg-emerald-500 text-slate-950 shadow-md shadow-emerald-500/20"
                            : "bg-slate-800 text-slate-400 border border-slate-700"
                        }`}>
                          {isDone ? <Check className="w-4 h-4 stroke-[3]" /> : i + 1}
                        </div>

                        <div className="bg-slate-950/70 p-3.5 rounded-xl border border-slate-800 flex-1">
                          <div className="flex justify-between items-center">
                            <span className="font-medium text-sm text-slate-200">{stageDisplayTitle}</span>
                            {loggedEvent && (
                              <span className="text-[10px] font-mono text-slate-400">
                                {new Date(loggedEvent.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                              </span>
                            )}
                          </div>

                          <p className="text-xs text-slate-400 mt-1">
                            {loggedEvent ? loggedEvent.message : stg.desc}
                          </p>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            </>
          ) : (
            <div className="p-12 text-center text-slate-500">Select a processing job to inspect execution steps.</div>
          )}
        </div>

      </div>

    </div>
  );
}
