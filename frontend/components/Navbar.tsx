"use client";

import React, { useState } from "react";
import { 
  LayoutDashboard, 
  Newspaper, 
  Cpu, 
  Mail, 
  AlertTriangle, 
  ShieldCheck,
  Radio,
  RotateCcw,
  CheckCircle2,
  Search
} from "lucide-react";
import { resetDemo } from "@/lib/api";

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  activeAlertsCount?: number;
  onResetDemo?: () => void;
}

export function Navbar({ activeTab, setActiveTab, activeAlertsCount = 0, onResetDemo }: NavbarProps) {
  const [isResetting, setIsResetting] = useState(false);
  const [resetSuccess, setResetSuccess] = useState(false);

  const handleResetClick = async () => {
    setIsResetting(true);
    try {
      await resetDemo();
      setResetSuccess(true);
      if (onResetDemo) onResetDemo();
      setTimeout(() => setResetSuccess(false), 2500);
    } catch (err: any) {
      alert(`Error resetting system data: ${err.message}`);
    } finally {
      setIsResetting(false);
    }
  };

  const navItems = [
    { id: "overview", label: "Overview", icon: LayoutDashboard },
    { id: "sources", label: "Media Sources", icon: Newspaper },
    { id: "epaper-search", label: "ePaper Search", icon: Search },
    { id: "processing", label: "Processing", icon: Cpu },
    { id: "email", label: "Email Clippings", icon: Mail },
    { id: "alerts", label: "Alerts", icon: AlertTriangle, badge: activeAlertsCount },
    { id: "evidence", label: "Evidence", icon: ShieldCheck },
  ];

  return (
    <header className="bg-slate-900/95 backdrop-blur-md border-b border-slate-800/80 sticky top-0 z-40 shadow-sm">
      <div className="max-w-[1700px] mx-auto px-3 sm:px-6 lg:px-8">
        <div className="flex flex-wrap md:flex-nowrap items-center justify-between gap-3 min-h-[4rem] py-2">
          
          {/* Logo & Product Brand */}
          <div className="flex shrink-0 items-center gap-2.5">
            <div className="w-9 h-9 sm:w-10 sm:h-10 rounded-xl bg-blue-600 flex items-center justify-center shadow-md shadow-blue-500/20 ring-1 ring-white/10 shrink-0">
              <Radio className="w-4 h-4 sm:w-5 sm:h-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-bold text-base sm:text-lg tracking-tight text-white whitespace-nowrap">PressPulse AI</span>
                <span className="hidden xl:inline-block text-[10px] font-mono font-semibold uppercase bg-blue-500/10 text-blue-400 px-2 py-0.5 rounded border border-blue-500/20 whitespace-nowrap">
                  ENTERPRISE
                </span>
              </div>
              <p className="text-[11px] text-slate-400 font-medium hidden sm:block whitespace-nowrap">Print &amp; Regional Media Automation Engine</p>
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="flex items-center justify-center gap-1 sm:gap-1.5 md:gap-2 overflow-x-auto scrollbar-none py-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 sm:py-2 rounded-lg text-xs sm:text-sm font-semibold transition-all duration-150 shrink-0 whitespace-nowrap ${
                    isActive
                      ? "bg-slate-800 text-blue-400 border border-slate-700 shadow-sm"
                      : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60"
                  }`}
                >
                  <Icon className={`w-4 h-4 shrink-0 ${isActive ? "text-blue-400" : "text-slate-400"}`} />
                  <span className="inline">{item.label}</span>
                  {item.badge !== undefined && item.badge > 0 && (
                    <span className="ml-1 bg-red-500 text-white text-[10px] font-bold px-1.5 py-0.2 rounded-full shadow-sm">
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* Reset Demo & Status Indicator */}
          <div className="flex shrink-0 items-center gap-2 sm:gap-3">
            <button
              onClick={handleResetClick}
              disabled={isResetting}
              className={`px-2.5 py-1.5 rounded-lg text-[10px] sm:text-xs font-semibold flex items-center gap-1.5 border transition shadow-sm whitespace-nowrap ${
                resetSuccess
                  ? "bg-emerald-950 text-emerald-300 border-emerald-700"
                  : "bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white border-slate-700"
              }`}
              title="Reset database back to clean initial state"
            >
              {resetSuccess ? (
                <>
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                  <span>Reset Complete</span>
                </>
              ) : (
                <>
                  <RotateCcw className={`w-3.5 h-3.5 shrink-0 ${isResetting ? "animate-spin text-amber-400" : "text-slate-400"}`} />
                  <span>{isResetting ? "Resetting..." : "RESET SYSTEM DATA"}</span>
                </>
              )}
            </button>

            <div className="flex items-center gap-2 bg-emerald-950/70 px-2.5 sm:px-3 py-1.5 rounded-full border border-emerald-800/80 shadow-sm shrink-0 whitespace-nowrap">
              <span className="relative flex h-2 w-2 shrink-0">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
              </span>
              <span className="text-[10px] sm:text-[11px] text-emerald-300 font-mono font-semibold tracking-wide uppercase">Live Stream Active</span>
            </div>

          </div>

        </div>
      </div>
    </header>
  );
}
