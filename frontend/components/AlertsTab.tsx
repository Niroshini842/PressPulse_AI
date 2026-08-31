"use client";

import React, { useState } from "react";
import { 
  AlertTriangle, 
  CheckCircle2, 
  ShieldAlert, 
  ExternalLink,
  Filter,
  Check
} from "lucide-react";
import { updateAlertStatus } from "@/lib/api";

interface AlertsTabProps {
  alerts: any[];
  onAlertStatusChanged: () => void;
  onSelectEvidence: (articleOrAlertId: string) => void;
}

export function AlertsTab({ alerts, onAlertStatusChanged, onSelectEvidence }: AlertsTabProps) {
  const [filterRisk, setFilterRisk] = useState<string>("all");
  const [filterStatus, setFilterStatus] = useState<string>("all");

  const filteredAlerts = alerts.filter((alert) => {
    if (filterRisk !== "all" && alert.risk !== filterRisk) return false;
    if (filterStatus !== "all" && alert.status !== filterStatus) return false;
    return true;
  });

  const handleStatusUpdate = async (alertId: string, newStatus: string) => {
    try {
      await updateAlertStatus(alertId, newStatus);
      onAlertStatusChanged();
    } catch (err: any) {
      alert(`Failed to update status: ${err.message}`);
    }
  };

  return (
    <div className="space-y-6">
      
      {/* Header & Controls */}
      <div className="bg-slate-900 p-6 rounded-2xl border border-slate-800 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight">Alert Management Center</h2>
          <p className="text-sm text-slate-400 mt-1">
            Automated media crisis alerts triggered by PayU brand detection and negative sentiment / high risk scores
          </p>
        </div>

        {/* Filters */}
        <div className="flex items-center gap-3 bg-slate-950 p-1.5 rounded-xl border border-slate-800 text-xs">
          <Filter className="w-4 h-4 text-slate-400 ml-2" />
          <select 
            value={filterRisk} 
            onChange={(e) => setFilterRisk(e.target.value)}
            className="bg-transparent text-slate-300 focus:outline-none py-1 pr-2 font-medium"
          >
            <option value="all">All Risk Levels</option>
            <option value="High">High Risk</option>
            <option value="Medium">Medium Risk</option>
            <option value="Low">Low Risk</option>
          </select>

          <select 
            value={filterStatus} 
            onChange={(e) => setFilterStatus(e.target.value)}
            className="bg-transparent text-slate-300 focus:outline-none py-1 pr-2 border-l border-slate-800 font-medium"
          >
            <option value="all">All Statuses</option>
            <option value="New">New</option>
            <option value="Acknowledged">Acknowledged</option>
            <option value="Resolved">Resolved</option>
          </select>
        </div>
      </div>

      {/* Alerts Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-lg">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-300">
            <thead className="bg-slate-950 text-slate-400 text-xs uppercase tracking-wider font-mono border-b border-slate-800">
              <tr>
                <th className="p-4">Severity & Brand</th>
                <th className="p-4">Publication / Lang</th>
                <th className="p-4">Sentiment & Risk</th>
                <th className="p-4">Generated At</th>
                <th className="p-4">Status</th>
                <th className="p-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {filteredAlerts.length === 0 ? (
                <tr>
                  <td colSpan={6} className="p-8 text-center text-slate-500">
                    No alerts match the selected filter criteria.
                  </td>
                </tr>
              ) : (
                filteredAlerts.map((alert) => {
                  const isHigh = alert.risk === "High";
                  return (
                    <tr 
                      key={alert.alert_id}
                      className={`hover:bg-slate-800/40 transition ${
                        isHigh ? "bg-red-950/10" : ""
                      }`}
                    >
                      {/* Severity & Brand */}
                      <td className="p-4">
                        <div className="flex items-center gap-3">
                          <div className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 ${
                            isHigh ? "bg-red-500/20 text-red-400 border border-red-500/30" : "bg-amber-500/20 text-amber-400 border border-amber-500/30"
                          }`}>
                            <AlertTriangle className="w-4 h-4" />
                          </div>
                          <div>
                            <div className="font-bold text-white text-sm">{alert.brand}</div>
                            <div className="text-[11px] font-mono text-slate-400">{alert.alert_id}</div>
                          </div>
                        </div>
                      </td>

                      {/* Publication / Lang */}
                      <td className="p-4">
                        <div className="font-semibold text-slate-200">{alert.publication}</div>
                        <div className="text-xs text-slate-400">Page {alert.page} • {alert.language}</div>
                      </td>

                      {/* Sentiment & Risk */}
                      <td className="p-4">
                        <div className="flex items-center gap-2">
                          <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${
                            isHigh ? "bg-red-500 text-white shadow-md shadow-red-500/20" : "bg-amber-500/20 text-amber-400 border border-amber-500/30"
                          }`}>
                            {alert.risk} Risk ({alert.score}/100)
                          </span>
                          <span className="text-xs text-red-400 font-medium">({alert.sentiment})</span>
                        </div>
                      </td>

                      {/* Time */}
                      <td className="p-4 text-xs font-mono text-slate-400">
                        {new Date(alert.generated_at).toLocaleString()}
                      </td>

                      {/* Status */}
                      <td className="p-4">
                        <span className={`px-2.5 py-1 rounded text-xs font-semibold uppercase ${
                          alert.status === "New" 
                            ? "bg-red-500/10 text-red-400 border border-red-500/20"
                            : alert.status === "Acknowledged"
                            ? "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                            : "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                        }`}>
                          {alert.status}
                        </span>
                      </td>

                      {/* Actions */}
                      <td className="p-4 text-right">
                        <div className="flex items-center justify-end gap-2">
                          {alert.status === "New" && (
                            <button
                              onClick={() => handleStatusUpdate(alert.alert_id, "Acknowledged")}
                              className="px-2.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-medium border border-slate-700 transition"
                            >
                              Acknowledge
                            </button>
                          )}
                          {alert.status !== "Resolved" && (
                            <button
                              onClick={() => handleStatusUpdate(alert.alert_id, "Resolved")}
                              className="px-2.5 py-1.5 bg-emerald-950 hover:bg-emerald-900 text-emerald-400 rounded-lg text-xs font-medium border border-emerald-800 transition"
                            >
                              Resolve
                            </button>
                          )}
                          <button
                            onClick={() => onSelectEvidence(alert.article_id || alert.evidence_id)}
                            className="px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1 shadow-sm transition"
                          >
                            <ExternalLink className="w-3.5 h-3.5" />
                            Evidence
                          </button>
                        </div>
                      </td>

                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>

    </div>
  );
}
