import { useState, useCallback } from "react";
import type { AnalysisResult } from "../types";
import { colors, riskColors, riskIcons } from "../theme";
import { submitFeedback } from "../api";
import RiskGauge from "./RiskGauge";

interface ResultCardProps {
  result: AnalysisResult;
}

function simpleHash(str: string): string {
  let hash = 0;
  for (let i = 0; i < str.length; i++) {
    const char = str.charCodeAt(i);
    hash = (hash << 5) - hash + char;
    hash |= 0;
  }
  return Math.abs(hash).toString(16);
}

export default function ResultCard({ result }: ResultCardProps) {
  const { risk_level: level, risk_score: score } = result;
  const color = riskColors[level] || colors.textSecondary;
  const icon = riskIcons[level] || "⚪";

  const [feedbackSent, setFeedbackSent] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const handleFeedback = useCallback(
    async (feedback: "correct" | "incorrect" | "unsure") => {
      try {
        await submitFeedback(
          simpleHash(result.explanation),
          "user message",
          level,
          feedback
        );
        setFeedbackSent(feedback);
      } catch {
        setFeedbackSent("error");
      }
    },
    [result.explanation, level]
  );

  const handleShare = useCallback(async () => {
    const shareText = [
      `🛡️ Sachet Scam Analysis`,
      `Risk: ${level.toUpperCase()} (${score}/100)`,
      `Language: ${result.detected_language}`,
      "",
      result.red_flags.length > 0
        ? `🚩 Red Flags:\n${result.red_flags.map((f) => `  • ${f}`).join("\n")}`
        : "",
      "",
      result.explanation,
      "",
      "Analyzed with Sachet — Scam Message Detector",
    ]
      .filter(Boolean)
      .join("\n");

    try {
      await navigator.clipboard.writeText(shareText);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      const textarea = document.createElement("textarea");
      textarea.value = shareText;
      document.body.appendChild(textarea);
      textarea.select();
      document.execCommand("copy");
      document.body.removeChild(textarea);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  }, [result, level, score]);

  return (
    <div>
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
            fontSize: 18,
            fontWeight: 700,
            color: colors.textPrimary,
            margin: 0,
          }}
        >
          Analysis Results
        </h3>
        <button
          type="button"
          onClick={handleShare}
          style={{
            background: "none",
            border: `1px solid ${colors.border}`,
            borderRadius: 6,
            padding: "6px 12px",
            fontSize: 12,
            color: colors.textSecondary,
            cursor: "pointer",
            transition: "all 0.2s",
          }}
        >
          {copied ? "✅ Copied!" : "📋 Share"}
        </button>
      </div>

      <div
        style={{
          background: colors.cardBg,
          border: `1px solid ${colors.border}`,
          borderLeft: `5px solid ${color}`,
          borderRadius: 10,
          padding: 20,
          margin: "8px 0",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <span style={{ fontSize: 32 }}>{icon}</span>
          <div>
            <span
              style={{
                fontSize: 14,
                color: colors.textSecondary,
                textTransform: "uppercase",
                letterSpacing: 1,
              }}
            >
              {level} Risk
            </span>
            <div
              style={{
                fontSize: 28,
                fontWeight: 700,
                color,
              }}
            >
              {score}/100
            </div>
          </div>
        </div>
      </div>

      <RiskGauge score={score} level={level} confidenceScore={result.confidence_score} />

      <div
        style={{
          display: "inline-block",
          background: colors.bgLight,
          borderRadius: 6,
          padding: "4px 12px",
          fontSize: 13,
          color: colors.textSecondary,
          marginBottom: 20,
          marginTop: 4,
        }}
      >
        🌐 Detected language: <strong>{result.detected_language}</strong>
      </div>

      {result.red_flags.length > 0 && (
        <div style={{ marginBottom: 20 }}>
          <h4
            style={{
              fontSize: 16,
              fontWeight: 600,
              color: colors.textPrimary,
              marginBottom: 8,
            }}
          >
            🚩 Red Flags
          </h4>
          {result.red_flags.map((flag, i) => (
            <div
              key={i}
              style={{
                background: "rgba(211, 47, 47, 0.06)",
                borderLeft: `3px solid ${colors.highRisk}`,
                borderRadius: 4,
                padding: "8px 12px",
                margin: "4px 0",
                fontSize: 14,
              }}
            >
              {flag}
            </div>
          ))}
        </div>
      )}

      {result.safety_tips.length > 0 && (
        <div style={{ marginBottom: 20 }}>
          <h4
            style={{
              fontSize: 16,
              fontWeight: 600,
              color: colors.textPrimary,
              marginBottom: 8,
            }}
          >
            🛡️ Safety Tips
          </h4>
          {result.safety_tips.map((tip, i) => (
            <div
              key={i}
              style={{
                background: level === "high"
                  ? "rgba(211, 47, 47, 0.04)"
                  : level === "medium"
                    ? "rgba(245, 166, 35, 0.06)"
                    : "rgba(56, 142, 60, 0.06)",
                borderLeft: `3px solid ${color}`,
                borderRadius: 4,
                padding: "8px 12px",
                margin: "4px 0",
                fontSize: 14,
              }}
            >
              {tip}
            </div>
          ))}
        </div>
      )}

      <div style={{ marginBottom: 20 }}>
        <h4
          style={{
            fontSize: 16,
            fontWeight: 600,
            color: colors.textPrimary,
            marginBottom: 8,
          }}
        >
          📝 Explanation
        </h4>
        <div
          style={{
            background: colors.cardBg,
            border: `1px solid ${colors.border}`,
            borderRadius: 8,
            padding: 14,
            fontSize: 14,
            lineHeight: 1.6,
          }}
        >
          {result.explanation}
        </div>
      </div>

      <div style={{ marginBottom: 20 }}>
        <h4
          style={{
            fontSize: 16,
            fontWeight: 600,
            color: colors.textPrimary,
            marginBottom: 8,
          }}
        >
          🇳🇵 नेपालीमा व्याख्या
        </h4>
        <div
          style={{
            background: colors.cardBg,
            border: `1px solid ${colors.border}`,
            borderRadius: 8,
            padding: 14,
            fontSize: 14,
            lineHeight: 1.6,
          }}
        >
          {result.explanation_nepali}
        </div>
      </div>

      <div
        style={{
          background: colors.bgLight,
          borderRadius: 8,
          padding: "12px 16px",
          marginTop: 16,
        }}
      >
        <p
          style={{
            fontSize: 12,
            color: colors.textSecondary,
            margin: "0 0 8px",
            fontWeight: 600,
          }}
        >
          Was this analysis helpful?
        </p>
        <div style={{ display: "flex", gap: 8 }}>
          {(["correct", "incorrect", "unsure"] as const).map((fb) => (
            <button
              key={fb}
              type="button"
              onClick={() => handleFeedback(fb)}
              disabled={!!feedbackSent}
              style={{
                flex: 1,
                padding: "6px 12px",
                border: `1px solid ${feedbackSent === fb ? colors.primaryRed : colors.border}`,
                borderRadius: 6,
                background:
                  feedbackSent === fb ? "rgba(200, 16, 46, 0.06)" : colors.cardBg,
                cursor: feedbackSent ? "default" : "pointer",
                fontSize: 12,
                color:
                  feedbackSent === fb ? colors.primaryRed : colors.textSecondary,
                fontWeight: feedbackSent === fb ? 600 : 400,
                transition: "all 0.2s",
              }}
            >
              {fb === "correct"
                ? "👍 Yes"
                : fb === "incorrect"
                  ? "👎 No"
                  : "🤷 Not sure"}
            </button>
          ))}
        </div>
        {feedbackSent && feedbackSent !== "error" && (
          <p
            style={{
              fontSize: 11,
              color: colors.lowRisk,
              margin: "6px 0 0",
            }}
          >
            Thank you for your feedback!
          </p>
        )}
        {feedbackSent === "error" && (
          <p
            style={{
              fontSize: 11,
              color: colors.highRisk,
              margin: "6px 0 0",
            }}
          >
            Failed to send feedback. Please try again.
          </p>
        )}
      </div>
    </div>
  );
}
