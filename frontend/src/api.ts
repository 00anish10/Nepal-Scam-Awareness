import axios from "axios";
import type { AnalysisResult, Country, SafetyTipsResponse } from "./types";

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE,
  timeout: 60000,
});

export async function analyzeMessage(
  message: string,
  country: Country
): Promise<AnalysisResult> {
  const { data } = await api.post<AnalysisResult>("/analyze", {
    message,
    country,
  });
  return data;
}

export async function fetchSafetyTips(
  riskLevel?: string
): Promise<SafetyTipsResponse> {
  const params = riskLevel ? { risk_level: riskLevel } : {};
  const { data } = await api.get<SafetyTipsResponse>("/safety-tips", {
    params,
  });
  return data;
}

export async function submitFeedback(
  messageHash: string,
  originalMessage: string,
  reportedRisk: string,
  userFeedback: "correct" | "incorrect" | "unsure"
): Promise<void> {
  await api.post("/feedback", {
    message_hash: messageHash,
    original_message: originalMessage,
    reported_risk: reportedRisk,
    user_feedback: userFeedback,
  });
}
