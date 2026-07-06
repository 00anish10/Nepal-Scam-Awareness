export interface AnalysisResult {
  detected_language: string;
  risk_score: number;
  risk_level: "low" | "medium" | "high";
  confidence_score: number;
  red_flags: string[];
  safety_tips: string[];
  explanation: string;
  explanation_nepali: string;
}

export type Country =
  | "Nepal"
  | "India"
  | "Bangladesh"
  | "Philippines"
  | "Pakistan"
  | "Other / General";

export interface HistoryEntry {
  id: string;
  message: string;
  country: Country;
  result: AnalysisResult;
  timestamp: number;
}

export interface SampleMessage {
  label: string;
  message: string;
  country: Country;
  description: string;
}

export interface SafetyTipsResponse {
  risk_level: string;
  tips: string[];
}
