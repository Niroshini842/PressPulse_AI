"use client";

import React, { useState } from "react";
import { 
  Mail, 
  Paperclip, 
  Play, 
  RotateCw, 
  CheckCircle2, 
  AlertTriangle,
  ExternalLink,
  Inbox,
  ArrowRight,
  Sparkles
} from "lucide-react";
import { processEmail } from "@/lib/api";

interface EmailInboxTabProps {
  emails: any[];
  onEmailProcessed: () => void;
  onSelectEvidence: (articleOrAlertId: string) => void;
}

export function EmailInboxTab({ emails, onEmailProcessed, onSelectEvidence }: EmailInboxTabProps) {
  const [processingId, setProcessingId] = useState<string | null>(null);
  const [processingStep, setProcessingStep] = useState<string | null>(null);
  const [processedResult, setProcessedResult] = useState<any | null>(null);

  const handleProcessEmail = async (email: any) => {
    setProcessingId(email.email_id);
    setProcessingStep("Attachment extracted → Running OCR pipeline...");
    try {
      setTimeout(() => setProcessingStep("Language detected: Tamil → Machine Translation..."), 500);
      setTimeout(() => setProcessingStep("Entity Guard: PayU & RBI preserved → Risk Scoring..."), 1000);
      
      const res = await processEmail(email.email_id);
      setProcessedResult(res.result);
      onEmailProcessed();
    } catch (err: any) {
      alert(`Error processing email: ${err.message}`);
    } finally {
      setProcessingId(null);
      setProcessingStep(null);
    }
  };

  return (
    <div className="space-y-6">
      
      {/* Header */}
      <div className="bg-slate-900 p-6 rounded-2xl border border-slate-800 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight">Regional Bureau Email Inbox</h2>
          <p className="text-sm text-slate-400 mt-1">
            Simulated regional bureau clipping channel — Attachments enter the unified processing pipeline: OCR → Translation → Analysis → Alert
          </p>
        </div>

        <div className="flex items-center gap-2 bg-slate-950 px-3 py-1.5 rounded-xl border border-slate-800">
          <Inbox className="w-4 h-4 text-purple-400" />
          <span className="text-xs text-slate-300 font-mono">Bureau Inbox Channel</span>
        </div>
      </div>

      {/* Processing Live Progress Bar (During execution) */}
      {processingId && (
        <div className="p-5 bg-blue-950/80 border border-blue-800 rounded-2xl animate-fade-in space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <RotateCw className="w-5 h-5 text-blue-400 animate-spin" />
              <span className="font-bold text-white text-sm uppercase tracking-wide">PROCESSING CLIPPING THROUGH UNIFIED PIPELINE</span>
            </div>
            <span className="text-xs font-mono text-blue-300 font-semibold">{processingStep}</span>
          </div>

          <div className="grid grid-cols-5 gap-2 text-center text-[11px] font-mono text-slate-300">
            <div className="p-1.5 rounded bg-slate-950 border border-slate-800 text-blue-400 font-bold">1. Ingest</div>
            <div className="p-1.5 rounded bg-slate-950 border border-slate-800 text-blue-400 font-bold">2. OCR</div>
            <div className="p-1.5 rounded bg-slate-950 border border-slate-800 text-purple-400 font-bold">3. Translate</div>
            <div className="p-1.5 rounded bg-slate-950 border border-slate-800 text-amber-400 font-bold">4. Analyze</div>
            <div className="p-1.5 rounded bg-slate-950 border border-slate-800 text-red-400 font-bold">5. Alert</div>
          </div>
        </div>
      )}

      {/* Processed Alert Notification Banner */}
      {processedResult && !processingId && (
        <div className="p-5 bg-emerald-950/80 border border-emerald-800 rounded-2xl flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 animate-fade-in">
          <div className="flex items-center gap-3">
            <CheckCircle2 className="w-6 h-6 text-emerald-400 shrink-0" />
            <div>
              <div className="font-bold text-white text-sm">Clipping Processed via Unified Pipeline</div>
              <div className="text-xs text-emerald-300/90 mt-0.5">
                Language: <strong className="text-white">{processedResult.language}</strong> • Risk Level: <span className="font-bold uppercase text-red-300">{processedResult.risk_level}</span> ({processedResult.sentiment} Sentiment)
              </div>
            </div>
          </div>

          <button
            onClick={() => onSelectEvidence(processedResult.document_id)}
            className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-bold flex items-center gap-1.5 shadow-md shadow-emerald-600/20 shrink-0 uppercase tracking-wide"
          >
            <ExternalLink className="w-4 h-4" />
            INSPECT EVIDENCE
          </button>
        </div>
      )}

      {/* Email Inbox Table / Cards */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-lg">
        <div className="p-4 border-b border-slate-800 text-xs font-bold text-slate-400 uppercase tracking-wider">
          Bureau Messages ({emails.length})
        </div>

        <div className="divide-y divide-slate-800">
          {emails.map((email) => {
            const isProcessing = processingId === email.email_id;
            const isProcessed = email.status === "PROCESSED";
            const displayStatus = isProcessed ? "PROCESSED" : "READY FOR PROCESSING";

            return (
              <div 
                key={email.email_id}
                className="p-6 hover:bg-slate-800/40 transition flex flex-col md:flex-row justify-between items-start md:items-center gap-5"
              >
                <div className="space-y-2.5 max-w-xl">
                  <div className="flex items-center gap-3 flex-wrap">
                    <span className="font-bold text-white text-sm">{email.sender}</span>
                    <span className="text-xs text-slate-400 font-mono">Received: {email.received_at}</span>
                    <span className={`px-2.5 py-0.5 rounded text-[11px] font-bold uppercase tracking-wide ${
                      isProcessed 
                        ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/30"
                        : "bg-amber-500/20 text-amber-300 border border-amber-500/30 font-extrabold"
                    }`}>
                      {displayStatus}
                    </span>
                  </div>

                  <div className="text-base font-semibold text-slate-200">{email.subject}</div>

                  {/* Attachment Pill */}
                  <div className="inline-flex items-center gap-2 bg-slate-950 px-3 py-1.5 rounded-lg border border-slate-800 text-xs text-slate-300 font-mono">
                    <Paperclip className="w-3.5 h-3.5 text-blue-400" />
                    <span>Attachment: <strong>{email.attachment_name}</strong></span>
                    <span className="text-slate-500 text-[10px]">(Tamil Newspaper Image Clipping)</span>
                  </div>
                </div>

                {/* Conditional Actions for READY vs PROCESSED */}
                <div className="flex items-center gap-3 shrink-0">
                  {isProcessed ? (
                    /* Show ONLY INSPECT EVIDENCE when PROCESSED */
                    <button
                      onClick={() => onSelectEvidence(email.document_id)}
                      className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold flex items-center gap-2 shadow-md transition tracking-wide uppercase"
                    >
                      <ExternalLink className="w-4 h-4" />
                      INSPECT EVIDENCE
                    </button>
                  ) : (
                    /* Show ONLY PROCESS CLIPPING when READY */
                    <button
                      onClick={() => handleProcessEmail(email)}
                      disabled={isProcessing}
                      className="px-6 py-3 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white rounded-xl text-xs font-extrabold flex items-center gap-2 shadow-lg shadow-blue-600/30 transition uppercase tracking-wider"
                    >
                      {isProcessing ? (
                        <>
                          <RotateCw className="w-4 h-4 animate-spin text-white" />
                          Processing Pipeline Active...
                        </>
                      ) : (
                        <>
                          <Play className="w-4 h-4 fill-current text-white" />
                          PROCESS CLIPPING
                        </>
                      )}
                    </button>
                  )}
                </div>

              </div>
            );
          })}
        </div>
      </div>

    </div>
  );
}
