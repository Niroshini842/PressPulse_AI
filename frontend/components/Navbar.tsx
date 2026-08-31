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
  CheckCircle2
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
      alert(`Error resetting demo: ${err.message}`);
    } finally {
      setIsResetting(false);
    }
  };

  const navItems = [
    { id: "overview", label: "Overview", icon: LayoutDashboard },
    { id: "sources", label: "Media Sources", icon: Newspaper },
    { id: "processing", label: "Processing", icon: Cpu },
    { id: "email", label: "Email Clippings", icon: Mail },
    { id: "alerts", label: "Alerts", icon: AlertTriangle, badge: activeAlertsCount },
    { id: "evidence", label: "Evidence", icon: ShieldCheck },
  ];

  return (
    <header className="bg-slate-900/95 backdrop-blur-md border-b border-slate-800/80 sticky top-0 z-40 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between gap-2 h-16">
          
          {/* Logo & Product Brand */}
          <div className="flex shrink-0 items-center gap-2 lg:gap-3">
            <div className="w-10 h-10 rounded-xl bg-blue-600 flex items-center justify-center shadow-md shadow-blue-500/20 ring-1 ring-white/10">
              <Radio className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-bold text-lg tracking-tight text-white">PressPulse AI</span>
                <span className="hidden 2xl:inline text-[10px] font-mono font-semibold uppercase bg-blue-500/10 text-blue-400 px-2 py-0.5 rounded border border-blue-500/20">
                  HACKATHON MVP
                </span>
              </div>
              <p className="text-[11px] text-slate-400 font-medium hidden sm:block">Print &amp; Regional Media Automation Engine</p>
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="flex min-w-0 flex-1 justify-center gap-1 lg:gap-1.5 2xl:gap-3">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                    className={`flex items-center gap-1.5 px-2 lg:px-2.5 2xl:px-3.5 py-2 rounded-lg text-xs md:text-sm font-semibold transition-all duration-150 relative whitespace-nowrap ${
                    isActive
                      ? "bg-slate-800 text-blue-400 border border-slate-700 shadow-sm"
                      : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60"
                  }`}
                >
                  <Icon className={`w-4 h-4 ${isActive ? "text-blue-400" : "text-slate-400"}`} />
                  <span className="hidden md:inline">{item.label}</span>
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
          <div className="flex shrink-0 items-center gap-2 lg:gap-3 ml-1">
            <button
              onClick={handleResetClick}
              disabled={isResetting}
              className={`px-2 lg:px-2.5 py-1.5 rounded-lg text-[10px] lg:text-xs font-semibold flex items-center gap-1.5 border transition shadow-sm ${
                resetSuccess
                  ? "bg-emerald-950 text-emerald-300 border-emerald-700"
                  : "bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white border-slate-700"
              }`}
              title="Reset database back to clean initial demo state"
            >
              {resetSuccess ? (
                <>
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                  <span>Reset Complete</span>
                </>
              ) : (
                <>
                  <RotateCcw className={`w-3.5 h-3.5 ${isResetting ? "animate-spin text-amber-400" : "text-slate-400"}`} />
                  <span>{isResetting ? "Resetting..." : "RESET DEMO STATE"}</span>
                </>
              )}
            </button>

            <div className="hidden 2xl:flex items-center gap-2 bg-slate-950 px-3 py-1.5 rounded-full border border-slate-800">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
              <span className="text-[11px] text-slate-300 font-mono">Live AI Engine</span>
            </div>
          </div>

        </div>
      </div>
    </header>
  );
}
