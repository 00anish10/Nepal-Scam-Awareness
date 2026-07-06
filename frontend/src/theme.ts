export const colors = {
  primaryRed: "#C8102E",
  primaryBlue: "#1A3A5C",
  accentGold: "#F5A623",
  bgLight: "#F0F2F6",
  cardBg: "#FFFFFF",
  highRisk: "#D32F2F",
  mediumRisk: "#F57C00",
  lowRisk: "#388E3C",
  textPrimary: "#1A1A2E",
  textSecondary: "#6B7280",
  border: "#E5E7EB",
} as const;

export const riskColors: Record<string, string> = {
  high: colors.highRisk,
  medium: colors.mediumRisk,
  low: colors.lowRisk,
};

export const riskIcons: Record<string, string> = {
  high: "🔴",
  medium: "🟡",
  low: "🟢",
};
