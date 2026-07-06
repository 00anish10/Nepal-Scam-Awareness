import { colors, riskColors } from "../theme";

interface RiskGaugeProps {
  score: number;
  level: string;
  confidenceScore: number;
}

export default function RiskGauge({
  score,
  level,
  confidenceScore,
}: RiskGaugeProps) {
  const color = riskColors[level] || colors.textSecondary;
  const confidenceColor =
    confidenceScore >= 80
      ? colors.lowRisk
      : confidenceScore >= 50
        ? colors.mediumRisk
        : colors.accentGold;

  return (
    <div style={{ margin: "8px 0" }}>
      <div
        style={{
          width: "100%",
          height: 12,
          background: colors.bgLight,
          borderRadius: 6,
          overflow: "hidden",
        }}
      >
        <div
          style={{
            width: `${score}%`,
            height: "100%",
            background: color,
            borderRadius: 6,
            transition: "width 0.5s ease",
          }}
        />
      </div>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginTop: 4,
        }}
      >
        <span style={{ fontSize: 11, color: colors.textSecondary }}>
          0 — Risk Score — 100
        </span>
        <span style={{ fontSize: 11, color: confidenceColor }}>
          Model confidence: {confidenceScore}%
        </span>
      </div>
    </div>
  );
}
