"use client";

import React, { useState, useEffect } from "react";
import dynamic from "next/dynamic";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

const MapComponent = dynamic(() => import("@/components/MapPreview"), {
  ssr: false,
  loading: () => (
    <div className="w-full h-full min-h-[320px] rounded-xl bg-slate-900/50 flex flex-col items-center justify-center border border-slate-800 text-slate-500 gap-2">
      <div className="w-6 h-6 border-2 border-cyan-500/30 border-t-cyan-400 rounded-full animate-spin" />
      <span className="text-xs font-mono">Initializing Spatial Canvas...</span>
    </div>
  ),
});

const PRESETS = [
  { label: "Kathmandu UHI (2025)", query: "UHI in Kathmandu in 2025" },
  { label: "Chennai SUHI (2026 YTD)", query: "UHI of Chennai in 2026" },
  { label: "Pokhara Vegetation (2024)", query: "NDVI and vegetation dynamics of Pokhara in 2024" },
  { label: "Kathmandu Urban Growth", query: "Urban expansion of Kathmandu between 2018 and 2024" },
];

export default function GeoAIConsole() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<string | null>(null);
  const [bbox, setBbox] = useState<number[] | null>(null);
  const [copied, setCopied] = useState(false);
  const [activeStep, setActiveStep] = useState<number>(0);

  useEffect(() => {
    if (!loading) {
      setActiveStep(0);
      return;
    }
    const intervals = [
      setTimeout(() => setActiveStep(1), 1200),
      setTimeout(() => setActiveStep(2), 3500),
      setTimeout(() => setActiveStep(3), 6000),
      setTimeout(() => setActiveStep(4), 8500),
    ];
    return () => intervals.forEach(clearTimeout);
  }, [loading]);

  const handleRunPipeline = async (overrideQuery?: string) => {
    const targetQuery = overrideQuery || query;
    if (!targetQuery.trim()) return;

    setLoading(true);
    setReport(null);
    setBbox(null);

    // Use environment variable for production, fallback to localhost for local dev
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

    try {
      const response = await fetch(`${apiUrl}/api/research`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: targetQuery }),
      });

    try {
      const response = await fetch("http://localhost:8000/api/research", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: targetQuery }),
      });

      if (!response.ok) {
        throw new Error(`API returned status ${response.status}`);
      }

      const data = await response.json();
      setReport(data.report);
      setBbox(data.bbox && data.bbox.length === 4 ? data.bbox : null);
    } catch (err) {
      console.error(err);
      setReport("## Scoping Execution Error\n\nUnable to generate research dossier. Please verify that the FastAPI backend is running and the STAC/Groq endpoints are accessible.");
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <main className="min-h-screen flex flex-col bg-[#080c14] text-slate-200">
      {/* Top Header */}
      <header className="h-16 border-b border-slate-800/80 glass-panel px-6 flex items-center justify-between sticky top-0 z-50">
        <div className="flex items-center gap-3">
          <div className="relative flex items-center justify-center w-8 h-8 rounded-lg bg-cyan-950/80 border border-cyan-500/30">
            <span className="w-2.5 h-2.5 rounded-full bg-cyan-400 animate-ping absolute opacity-75" />
            <span className="w-2 h-2 rounded-full bg-cyan-400" />
          </div>
          <div>
            <h1 className="text-base font-semibold tracking-tight text-white flex items-center gap-2">
              GeoAI Research Agent
              <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded-full bg-cyan-950/80 border border-cyan-500/30 text-cyan-400">
                L2A / STAC Verified
              </span>
            </h1>
            <p className="text-xs text-slate-400">Autonomous Earth Observation Scoping Protocol</p>
          </div>
        </div>

        <div className="hidden md:flex items-center gap-4 text-xs font-mono">
          <div className="flex items-center gap-2 px-3 py-1 rounded-md bg-slate-900/60 border border-slate-800">
            <span className="w-2 h-2 rounded-full bg-emerald-400" />
            <span className="text-slate-400">Microsoft STAC (Landsat)</span>
          </div>
          <div className="flex items-center gap-2 px-3 py-1 rounded-md bg-slate-900/60 border border-slate-800">
            <span className="w-2 h-2 rounded-full bg-emerald-400" />
            <span className="text-slate-400">Element84 (Sentinel-2)</span>
          </div>
          <div className="flex items-center gap-2 px-3 py-1 rounded-md bg-slate-900/60 border border-slate-800">
            <span className="w-2 h-2 rounded-full bg-cyan-400" />
            <span className="text-slate-400">OpenAlex Engine</span>
          </div>
        </div>
      </header>

      {/* Main Workspace Layout */}
      <div className="flex-1 max-w-[1720px] w-full mx-auto p-4 sm:p-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Column: Controls, Stepper, Map Footprint (5 cols) */}
        <div className="lg:col-span-5 flex flex-col gap-5">
          
          {/* Query Console */}
          <div className="glass-panel rounded-2xl p-5 border border-slate-800/80 flex flex-col gap-3.5">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono uppercase tracking-wider text-slate-400 flex items-center gap-2">
                <span className="w-1.5 h-1.5 rounded-full bg-cyan-400" /> Research Intent Console
              </span>
              <span className="text-[11px] font-mono text-slate-500">Autonomous Mode</span>
            </div>

            <textarea
              rows={3}
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="e.g., Analyze UHI of Chennai in 2026 or NDVI dynamics of Pokhara in 2024..."
              className="w-full bg-slate-950/70 border border-slate-800 rounded-xl p-3.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500/50 focus:ring-1 focus:ring-cyan-500/30 transition-all font-sans resize-none"
            />

            {/* Presets */}
            <div className="flex flex-wrap gap-1.5">
              {PRESETS.map((preset, idx) => (
                <button
                  key={idx}
                  onClick={() => {
                    setQuery(preset.query);
                    handleRunPipeline(preset.query);
                  }}
                  className="text-xs font-mono px-2.5 py-1 rounded-lg bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 text-slate-400 hover:text-cyan-300 transition-colors"
                >
                  {preset.label}
                </button>
              ))}
            </div>

            <button
              onClick={() => handleRunPipeline()}
              disabled={loading || !query.trim()}
              className={`w-full py-3 px-4 rounded-xl font-medium text-sm flex items-center justify-center gap-2 transition-all ${
                loading
                  ? "bg-slate-800 text-slate-400 border border-slate-700 cursor-not-allowed"
                  : "bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-slate-950 font-semibold shadow-lg shadow-cyan-500/20 active:scale-[0.99]"
              }`}
            >
              {loading ? (
                <>
                  <div className="w-4 h-4 border-2 border-slate-400 border-t-cyan-400 rounded-full animate-spin" />
                  <span>Synthesizing Observation Protocol...</span>
                </>
              ) : (
                <>
                  <span>Execute Scoping Pipeline</span>
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 5l7 7m0 0l-7 7m7-7H3" />
                  </svg>
                </>
              )}
            </button>
          </div>

          {/* Stepper Status */}
          {loading && (
            <div className="glass-panel-glow rounded-2xl p-5 border border-cyan-500/30 flex flex-col gap-3">
              <span className="text-xs font-mono uppercase tracking-wider text-cyan-400 flex items-center justify-between">
                <span>Orchestration Execution</span>
                <span className="animate-pulse">Active</span>
              </span>

              <div className="space-y-2 text-xs font-mono">
                <div className={`p-2.5 rounded-lg border flex items-center justify-between ${activeStep >= 1 ? "bg-slate-900/90 border-cyan-500/40 text-cyan-300" : "bg-slate-950/40 border-slate-800 text-slate-500"}`}>
                  <span>1. Intent & Temporal Parser</span>
                  <span>{activeStep > 1 ? "✓ Resolved" : activeStep === 1 ? "Processing..." : "Pending"}</span>
                </div>
                <div className={`p-2.5 rounded-lg border flex items-center justify-between ${activeStep >= 2 ? "bg-slate-900/90 border-cyan-500/40 text-cyan-300" : "bg-slate-950/40 border-slate-800 text-slate-500"}`}>
                  <span>2. Multi-Sensor STAC Discovery (S2/Landsat)</span>
                  <span>{activeStep > 2 ? "✓ Verified" : activeStep === 2 ? "Querying..." : "Pending"}</span>
                </div>
                <div className={`p-2.5 rounded-lg border flex items-center justify-between ${activeStep >= 3 ? "bg-slate-900/90 border-cyan-500/40 text-cyan-300" : "bg-slate-950/40 border-slate-800 text-slate-500"}`}>
                  <span>3. Literature & Evidence Validator</span>
                  <span>{activeStep > 3 ? "✓ Validated" : activeStep === 3 ? "Verifying..." : "Pending"}</span>
                </div>
                <div className={`p-2.5 rounded-lg border flex items-center justify-between ${activeStep >= 4 ? "bg-slate-900/90 border-cyan-500/40 text-cyan-300" : "bg-slate-950/40 border-slate-800 text-slate-500"}`}>
                  <span>4. Scientific Protocol Synthesizer</span>
                  <span>{activeStep === 4 ? "Compiling..." : "Pending"}</span>
                </div>
              </div>
            </div>
          )}

          {/* AOI Footprint Map */}
          <div className="glass-panel rounded-2xl p-5 border border-slate-800/80 flex flex-col gap-3 flex-1 min-h-[340px]">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono uppercase tracking-wider text-slate-400 flex items-center gap-2">
                <span className="w-1.5 h-1.5 rounded-full bg-blue-400" /> Geographic Footprint (AOI)
              </span>
              {bbox && (
                <span className="text-[11px] font-mono text-cyan-400 bg-cyan-950/70 border border-cyan-500/30 px-2 py-0.5 rounded">
                  [{bbox.map((c) => c.toFixed(2)).join(", ")}]
                </span>
              )}
            </div>

            <div className="flex-1 rounded-xl overflow-hidden border border-slate-800/80 relative min-h-[260px]">
              <MapComponent bbox={bbox} />
            </div>
          </div>
        </div>

        {/* Right Column: Structured Dossier (7 cols) */}
        <div className="lg:col-span-7 flex flex-col">
          <div className="glass-panel rounded-2xl border border-slate-800/80 p-6 flex flex-col gap-4 min-h-[720px] max-h-[88vh] overflow-y-auto relative">
            
            {/* Header / Actions */}
            <div className="flex items-center justify-between pb-4 border-b border-slate-800 sticky top-0 bg-[#0c1322]/90 backdrop-blur-md z-10 -mx-6 px-6 -mt-2 pt-2">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-emerald-400" />
                <span className="text-xs font-mono uppercase tracking-wider text-slate-300">
                  GeoAI Research Scoping Dossier
                </span>
              </div>

              {report && (
                <button
                  onClick={() => copyToClipboard(report)}
                  className="text-xs font-mono px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 hover:border-cyan-500/40 text-slate-300 hover:text-cyan-300 flex items-center gap-1.5 transition-colors"
                >
                  {copied ? "✓ Copied" : "Copy Markdown"}
                </button>
              )}
            </div>

            {/* Markdown Body with Dedicated Visual Layers */}
            {report ? (
              <div className="space-y-4 text-slate-300 text-sm leading-relaxed">
                <ReactMarkdown
                  remarkPlugins={[remarkGfm]}
                  components={{
                    h1: ({ children }) => (
                      <div className="pt-2 pb-3 border-b border-slate-800 mb-6">
                        <h1 className="text-xl font-bold tracking-tight text-white flex items-center gap-2">
                          <span className="w-2 h-5 bg-gradient-to-b from-cyan-400 to-blue-600 rounded-sm inline-block" />
                          {children}
                        </h1>
                      </div>
                    ),
                    h2: ({ children }) => (
                      <div className="mt-8 mb-3 pt-3 border-t border-slate-800/80">
                        <h2 className="text-sm font-semibold uppercase tracking-wider text-cyan-400 flex items-center gap-2">
                          <span className="w-1.5 h-1.5 rounded-full bg-cyan-400" />
                          {children}
                        </h2>
                      </div>
                    ),
                    h3: ({ children }) => (
                      <h3 className="text-sm font-semibold text-slate-200 mt-4 mb-2">
                        {children}
                      </h3>
                    ),
                    p: ({ children }) => (
                      <p className="text-slate-300 text-sm leading-relaxed mb-3">{children}</p>
                    ),
                    ul: ({ children }) => (
                      <ul className="space-y-1.5 my-3 pl-5 list-disc text-slate-300 marker:text-cyan-400">{children}</ul>
                    ),
                    ol: ({ children }) => (
                      <ol className="space-y-1.5 my-3 pl-5 list-decimal text-slate-300 marker:text-cyan-400">{children}</ol>
                    ),
                    li: ({ children }) => (
                      <li className="text-sm leading-relaxed">{children}</li>
                    ),
                    table: ({ children }) => (
                      <div className="markdown-table-wrapper shadow-lg">
                        <table className="w-full text-left text-xs border-collapse font-sans">{children}</table>
                      </div>
                    ),
                    thead: ({ children }) => (
                      <thead className="bg-slate-900/90 border-b border-slate-800 text-cyan-300 font-mono uppercase text-[11px] tracking-wider">{children}</thead>
                    ),
                    th: ({ children }) => (
                      <th className="px-4 py-3 font-medium text-slate-200 border-r last:border-r-0 border-slate-800/80">{children}</th>
                    ),
                    td: ({ children }) => (
                      <td className="px-4 py-2.5 text-slate-300 border-t border-r last:border-r-0 border-slate-800/60 bg-slate-950/20">{children}</td>
                    ),
                    blockquote: ({ children }) => (
                      <blockquote className="border-l-2 border-cyan-500/60 bg-cyan-950/20 rounded-r-xl px-4 py-3 my-4 text-xs font-mono text-cyan-200 border border-t-0 border-b-0 border-r-0">
                        {children}
                      </blockquote>
                    ),
                    pre: ({ children }) => (
                      <div className="relative my-4 rounded-xl border border-slate-800 bg-slate-950 overflow-hidden">
                        <div className="px-4 py-1.5 bg-slate-900/90 border-b border-slate-800 flex items-center justify-between text-[11px] font-mono text-slate-400">
                          <span className="flex items-center gap-1.5">
                            <span className="w-2 h-2 rounded-full bg-cyan-400" />
                            Google Earth Engine Script (JavaScript)
                          </span>
                        </div>
                        <pre className="p-4 text-xs font-mono text-slate-200 overflow-x-auto leading-relaxed">{children}</pre>
                      </div>
                    ),
                    code: ({ className, children }) => {
                      const isInline = !className;
                      return isInline ? (
                        <code className="px-1.5 py-0.5 rounded bg-slate-900 border border-slate-800 text-cyan-300 font-mono text-xs">
                          {children}
                        </code>
                      ) : (
                        <code>{children}</code>
                      );
                    },
                    hr: () => <hr className="my-6 border-slate-800/80" />,
                  }}
                >
                  {report}
                </ReactMarkdown>
              </div>
            ) : loading ? (
              <div className="flex-1 flex flex-col items-center justify-center text-slate-500 gap-3 min-h-[400px]">
                <div className="w-8 h-8 border-2 border-cyan-500/20 border-t-cyan-400 rounded-full animate-spin" />
                <p className="text-xs font-mono">Synthesizing spatial constraints and sensor metadata...</p>
              </div>
            ) : (
              <div className="flex-1 flex flex-col items-center justify-center text-slate-500 gap-2 min-h-[400px] border border-dashed border-slate-800/80 rounded-xl p-8 text-center">
                <svg className="w-10 h-10 text-slate-700 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                <h3 className="text-sm font-medium text-slate-400">No Active Scoping Dossier</h3>
                <p className="text-xs text-slate-600 max-w-sm">
                  Enter a research question or select one of the study area presets to trigger the autonomous remote-sensing scoping pipeline.
                </p>
              </div>
            )}
          </div>
        </div>

      </div>
    </main>
  );
}