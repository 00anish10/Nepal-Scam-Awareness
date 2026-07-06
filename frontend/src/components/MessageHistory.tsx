import { useState, useEffect } from "react";
import type { HistoryEntry, AnalysisResult } from "../types";
import { colors, riskColors, riskIcons } from "../theme";

const STORAGE_KEY = "sachet_history";
const MAX_HISTORY = 20;

export function useMessageHistory() {
  const [history, setHistory] = useState<HistoryEntry[]>([]);

  useEffect(() => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) {
        setHistory(JSON.parse(stored));
      }
    } catch {
      // ignore corrupt storage
    }
  }, []);

  const addEntry = (message: string, country: string, result: AnalysisResult) => {
    const entry: HistoryEntry = {
      id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6),
      message: message.slice(0, 200),
      country: country as HistoryEntry["country"],
      result,
      timestamp: Date.now(),
    };
    const updated = [entry, ...history].slice(0, MAX_HISTORY);
    setHistory(updated);
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
    } catch {
      // storage full or unavailable
    }
  };

  const clearHistory = () => {
    setHistory([]);
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch {
      // ignore
    }
  };

  return { history, addEntry, clearHistory };
}

interface MessageHistoryProps {
  history: HistoryEntry[];
  onSelect: (entry: HistoryEntry) => void;
  onClear: () => void;
}

export default function MessageHistory({
  history,
  onSelect,
  onClear,
}: MessageHistoryProps) {
  if (history.length === 0) return null;

  return (
    <div style={{ marginTop: 32 }}>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: 8,
        }}
      >
        <h3
          style={{
            fontSize: 16,
            fontWeight: 600,
            color: colors.textPrimary,
            margin: 0,
          }}
        >
          📜 Recent Analyses
        </h3>
        <button
          type="button"
          onClick={onClear}
          style={{
            background: "none",
            border: "none",
            fontSize: 11,
            color: colors.textSecondary,
            cursor: "pointer",
            textDecoration: "underline",
          }}
        >
          Clear history
        </button>
      </div>
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          gap: 6,
        }}
      >
        {history.map((entry) => {
          const level = entry.result.risk_level;
          const color = riskColors[level] || colors.textSecondary;
          const icon = riskIcons[level] || "⚪";

          return (
            <button
              key={entry.id}
              type="button"
              onClick={() => onSelect(entry)}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 10,
                width: "100%",
                textAlign: "left",
                background: colors.cardBg,
                border: `1px solid ${colors.border}`,
                borderRadius: 8,
                padding: "10px 14px",
                cursor: "pointer",
                transition: "all 0.15s",
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.borderColor = color;
                e.currentTarget.style.boxShadow = `0 0 0 1px ${color}`;
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.borderColor = colors.border;
                e.currentTarget.style.boxShadow = "none";
              }}
            >
              <span style={{ fontSize: 18 }}>{icon}</span>
              <div style={{ flex: 1, minWidth: 0 }}>
                <div
                  style={{
                    fontSize: 12,
                    color: colors.textPrimary,
                    fontWeight: 600,
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                    whiteSpace: "nowrap",
                  }}
                >
                  {entry.message}
                </div>
                <div
                  style={{
                    fontSize: 10,
                    color: colors.textSecondary,
                    marginTop: 2,
                  }}
                >
                  {entry.country} ·{" "}
                  {new Date(entry.timestamp).toLocaleDateString()},{" "}
                  {entry.result.detected_language}
                </div>
              </div>
              <span
                style={{
                  fontSize: 11,
                  fontWeight: 700,
                  color,
                  whiteSpace: "nowrap",
                }}
              >
                {entry.result.risk_score}/100
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
