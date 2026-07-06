import { useState, useCallback } from "react";
import type { AnalysisResult, Country, HistoryEntry } from "./types";
import { analyzeMessage } from "./api";
import { colors } from "./theme";
import Header from "./components/Header";
import InputForm from "./components/InputForm";
import ResultCard from "./components/ResultCard";
import MessageHistory, { useMessageHistory } from "./components/MessageHistory";

export default function App() {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const { history, addEntry, clearHistory } = useMessageHistory();

  const handleAnalyze = useCallback(
    async (message: string, country: Country) => {
      setLoading(true);
      setError(null);
      setResult(null);
      try {
        const data = await analyzeMessage(message, country);
        setResult(data);
        addEntry(message, country, data);
      } catch (err: unknown) {
        const msg =
          err instanceof Error
            ? err.message
            : "Analysis failed. Please try again.";
        setError(msg);
      } finally {
        setLoading(false);
      }
    },
    [addEntry]
  );

  const handleHistorySelect = useCallback((entry: HistoryEntry) => {
    setResult(entry.result);
    setError(null);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }, []);

  // Extract args from result to pass to a new analysis
  // (the result card doesn't remount; we just show it)
  return (
    <>
      <Header />

      <hr
        style={{
          border: "none",
          borderTop: `1px solid ${colors.border}`,
          margin: "24px 0",
        }}
      />

      <InputForm onAnalyze={handleAnalyze} loading={loading} />

      {error && (
        <div
          style={{
            background: "rgba(211, 47, 47, 0.08)",
            border: `1px solid ${colors.highRisk}`,
            borderRadius: 8,
            padding: "12px 16px",
            marginTop: 16,
            color: colors.highRisk,
            fontSize: 14,
          }}
        >
          {error}
        </div>
      )}

      {loading && !result && (
        <div
          style={{
            marginTop: 24,
            display: "flex",
            flexDirection: "column",
            gap: 12,
          }}
        >
          <div
            style={{
              height: 80,
              background: `linear-gradient(90deg, ${colors.bgLight} 25%, ${colors.cardBg} 50%, ${colors.bgLight} 75%)`,
              backgroundSize: "200% 100%",
              borderRadius: 10,
              animation: "shimmer 1.5s ease-in-out infinite",
            }}
          />
          <div
            style={{
              height: 12,
              width: "60%",
              background: colors.bgLight,
              borderRadius: 6,
            }}
          />
          <div
            style={{
              height: 60,
              background: colors.bgLight,
              borderRadius: 8,
            }}
          />
          <div
            style={{
              height: 60,
              background: colors.bgLight,
              borderRadius: 8,
            }}
          />
        </div>
      )}

      {result && (
        <>
          <hr
            style={{
              border: "none",
              borderTop: `1px solid ${colors.border}`,
              margin: "24px 0",
            }}
          />
          <ResultCard result={result} />
        </>
      )}

      <MessageHistory
        history={history}
        onSelect={handleHistorySelect}
        onClear={clearHistory}
      />

      <hr
        style={{
          border: "none",
          borderTop: `1px solid ${colors.border}`,
          margin: "32px 0 16px",
        }}
      />

      <footer
        style={{
          textAlign: "center",
          fontSize: 12,
          color: colors.textSecondary,
        }}
      >
        सचेत · Sachet · Built for the Nepal Scam Awareness Hackathon 2026
      </footer>
    </>
  );
}
