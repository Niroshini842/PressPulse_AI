import React, { useState, useEffect } from "react";
import { Search, Filter, Newspaper, Calendar, ShieldAlert, ExternalLink, Sparkles, FileText, CheckCircle2 } from "lucide-react";
import { searchEPapers } from "@/lib/api";

interface EPaperSearchViewProps {
  onSelectArticle: (articleId: str) => void;
}

export function EPaperSearchView({ onSelectArticle }: EPaperSearchViewProps) {
  const [query, setQuery] = useState("Porvorim");
  const [publication, setPublication] = useState("");
  const [edition, setEdition] = useState("");
  const [language, setLanguage] = useState("");
  const [riskLevel, setRiskLevel] = useState("");
  const [results, setResults] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [totalResults, setTotalResults] = useState(0);
  const [hasSearched, setHasSearched] = useState(false);

  const handleSearch = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setLoading(true);
    setHasSearched(true);
    try {
      const res = await searchEPapers({
        q: query,
        publication,
        edition,
        language,
        risk_level: riskLevel,
      });
      setResults(res.results || []);
      setTotalResults(res.total_results || 0);
    } catch (err) {
      console.error("Error searching ePaper OCR:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleSearch();
  }, []);

  const highlightSnippet = (snippet: str, keyword: str) => {
    if (!keyword.trim()) return snippet;
    const parts = snippet.split(new RegExp(`(${keyword})`, "gi"));
    return (
      <span>
        {parts.map((part, i) =>
          part.toLowerCase() === keyword.toLowerCase() ? (
            <mark key={i} className="bg-amber-500/30 text-amber-200 px-1 py-0.5 rounded font-semibold border border-amber-500/40">
              {part}
            </mark>
          ) : (
            part
          )
        )}
      </span>
    );
  };

  return (
    <div className="space-y-6">
      
      {/* Header Banner */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 border-b border-slate-800 pb-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs font-mono font-bold text-blue-400 bg-blue-500/10 px-2.5 py-0.5 rounded border border-blue-500/20">
                OCR PAGE INDEX
              </span>
              <h1 className="text-xl sm:text-2xl font-bold text-white tracking-tight">ePaper Search &amp; Page-Level Verification</h1>
            </div>
            <p className="text-xs text-slate-400 mt-1">
              Search across raw harvested print ePaper page OCR text with exact publisher page-number traceability.
            </p>
          </div>

          <div className="flex items-center gap-2 text-xs font-mono text-emerald-400 bg-emerald-500/10 px-3 py-1.5 rounded-lg border border-emerald-500/20">
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            <span>Strict Page-Level OCR Isolation</span>
          </div>
        </div>

        {/* Search Bar Form */}
        <form onSubmit={handleSearch} className="space-y-4">
          <div className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1">
              <Search className="w-5 h-5 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search ePaper OCR (e.g. Porvorim, PayU, Garbage, Dementia)..."
                className="w-full bg-slate-950 border border-slate-700 text-white placeholder-slate-500 text-sm rounded-xl pl-11 pr-4 py-3 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="px-6 py-3 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-sm font-bold flex items-center justify-center gap-2 shadow-lg shadow-blue-500/20 transition disabled:opacity-50"
            >
              <Search className="w-4 h-4" />
              {loading ? "Searching..." : "SEARCH EPAPER OCR"}
            </button>
          </div>

          {/* Filters Bar */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs pt-1">
            <div>
              <label className="block text-slate-400 font-mono mb-1">Publication</label>
              <select
                value={publication}
                onChange={(e) => setPublication(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-blue-500"
              >
                <option value="">All Publications</option>
                <option value="Navhind Times">Navhind Times</option>
                <option value="Dainik Jagran">Dainik Jagran</option>
                <option value="Dainik Bhaskar">Dainik Bhaskar</option>
                <option value="Eenadu">Eenadu</option>
                <option value="The Hindu">The Hindu</option>
                <option value="Times of India">Times of India</option>
              </select>
            </div>

            <div>
              <label className="block text-slate-400 font-mono mb-1">Language</label>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-blue-500"
              >
                <option value="">All Languages</option>
                <option value="English">English</option>
                <option value="Hindi">Hindi</option>
                <option value="Telugu">Telugu</option>
                <option value="Tamil">Tamil</option>
              </select>
            </div>

            <div>
              <label className="block text-slate-400 font-mono mb-1">Risk Level</label>
              <select
                value={riskLevel}
                onChange={(e) => setRiskLevel(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-blue-500"
              >
                <option value="">All Risk Levels</option>
                <option value="High">High Risk</option>
                <option value="Medium">Medium Risk</option>
                <option value="Low">Low Risk</option>
              </select>
            </div>

            <div className="flex items-end">
              <button
                type="button"
                onClick={() => {
                  setPublication("");
                  setEdition("");
                  setLanguage("");
                  setRiskLevel("");
                  setQuery("");
                }}
                className="w-full px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-semibold transition"
              >
                Clear Filters
              </button>
            </div>
          </div>
        </form>
      </div>

      {/* Results Section */}
      <div className="space-y-4">
        <div className="flex items-center justify-between text-xs font-mono text-slate-400 px-1">
          <span>Search Results ({totalResults} matches found)</span>
          {query && <span>Query: &quot;{query}&quot;</span>}
        </div>

        {loading ? (
          <div className="p-16 text-center text-slate-400 flex flex-col items-center justify-center space-y-4 bg-slate-900 border border-slate-800 rounded-2xl">
            <div className="w-8 h-8 rounded-full border-2 border-blue-500 border-t-transparent animate-spin"></div>
            <span className="font-semibold text-sm text-slate-300">Scanning page-level OCR text index...</span>
          </div>
        ) : results.length === 0 ? (
          <div className="p-16 text-center text-slate-400 space-y-3 bg-slate-900 border border-slate-800 rounded-2xl">
            <FileText className="w-10 h-10 mx-auto text-slate-600" />
            <div className="font-bold text-base text-slate-300">
              {hasSearched ? "No matching ePaper pages found" : "Enter a search query to search ePaper OCR"}
            </div>
            <p className="text-xs text-slate-500 max-w-sm mx-auto">
              Try searching for keywords like &quot;Porvorim&quot;, &quot;PayU&quot;, &quot;Garbage&quot;, or &quot;Dementia&quot;.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4">
            {results.map((res) => (
              <div
                key={res.result_id}
                className="bg-slate-900 border border-slate-800 hover:border-slate-700 rounded-2xl p-5 shadow-lg flex flex-col md:flex-row justify-between gap-5 transition group"
              >
                <div className="space-y-3 flex-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="px-2.5 py-0.5 rounded text-xs font-mono font-bold bg-blue-500/10 text-blue-400 border border-blue-500/20">
                      {res.publication}
                    </span>
                    <span className="text-xs text-slate-300 font-semibold">{res.edition}</span>
                    <span className="text-xs text-slate-400 font-mono">• {res.issue_date}</span>
                    <span className="px-2 py-0.5 rounded text-xs font-mono font-bold bg-purple-500/10 text-purple-300 border border-purple-500/20">
                      PAGE {res.publisher_page_number}
                    </span>
                    <span className="px-2 py-0.5 rounded text-xs font-mono text-slate-400 bg-slate-950 border border-slate-800">
                      OCR {Math.round((res.ocr_confidence || 0.99) * 100)}%
                    </span>
                    {res.risk_level === "High" && (
                      <span className="px-2 py-0.5 rounded text-xs font-mono font-bold bg-red-500/20 text-red-400 border border-red-500/30">
                        HIGH RISK
                      </span>
                    )}
                  </div>

                  <h3 className="text-lg font-bold text-white leading-snug group-hover:text-blue-400 transition">
                    {res.headline}
                  </h3>

                  <div className="p-3 bg-slate-950 rounded-xl border border-slate-800/80 text-xs text-slate-300 font-mono leading-relaxed">
                    <div className="text-[10px] text-slate-500 uppercase tracking-wider mb-1 font-sans">
                      Matching Page OCR Snippet:
                    </div>
                    {highlightSnippet(res.matched_snippet, query)}
                  </div>
                </div>

                <div className="flex flex-row md:flex-col justify-between md:justify-center items-end gap-3 shrink-0 border-t md:border-t-0 md:border-l border-slate-800 pt-3 md:pt-0 md:pl-5">
                  <div className="text-right">
                    <div className="text-[10px] font-mono text-slate-500 uppercase">Publisher Page</div>
                    <div className="text-base font-bold text-blue-400 font-mono">Page {res.publisher_page_number}</div>
                  </div>

                  <button
                    onClick={() => onSelectArticle(res.article_id || res.page_id)}
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold uppercase tracking-wider flex items-center gap-1.5 shadow-md shadow-blue-500/20 transition whitespace-nowrap"
                  >
                    <ExternalLink className="w-3.5 h-3.5" />
                    VIEW EXACT PAGE
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
