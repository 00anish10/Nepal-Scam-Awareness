import { useState, useRef } from "react";
import type { Country, SampleMessage } from "../types";
import { colors } from "../theme";

interface InputFormProps {
  onAnalyze: (message: string, country: Country) => void;
  loading: boolean;
}

const COUNTRIES: Country[] = [
  "Nepal",
  "India",
  "Bangladesh",
  "Philippines",
  "Pakistan",
  "Other / General",
];

const MAX_CHARS = 3000;

const SAMPLE_MESSAGES: SampleMessage[] = [
  {
    label: "⚠️ Fake Khalti phishing",
    description: "Phishing link with urgency",
    message:
      "🔴 URGENT: Your Khalti account will be BLOCKED in 2 hours! Your KYC documents are incomplete. Update now: khalti-update.xyz",
    country: "Nepal",
  },
  {
    label: "💼 Gulf job scam",
    description: "Fake recruitment fee request",
    message:
      "Hajur lai Dubai ma job offer cha, salary 60000 NPR monthly, free visa ra ticket. Tara registration ko lagi 5000 agadi pathaunu parxa WhatsApp ma.",
    country: "Nepal",
  },
  {
    label: "🎁 Lottery scam",
    description: "Fake Ncell prize win",
    message:
      "Congratulations! Your number has won NPR 500,000 in the Ncell Lucky Draw 2026. To claim your prize, send your full name, citizenship number, and a processing fee of Rs. 2,500.",
    country: "Nepal",
  },
  {
    label: "💘 Romance scam",
    description: "Fake emergency request",
    message:
      "Hi sweetie, I saw your profile and I think you're really beautiful. I'm an American engineer working on an oil rig. My wallet was stolen and I need $500 to get my documents back. Can you send via Western Union?",
    country: "Other / General",
  },
  {
    label: "✅ Safe bank notification",
    description: "Normal banking message",
    message:
      "Your NIC Asia Bank statement for May 2026 is now available. Log in to the NIC Asia mobile app to view it. For help, call customer service at 01-4228290.",
    country: "Nepal",
  },
  {
    label: "✅ Normal scholarship chat",
    description: "Personal conversation",
    message:
      "Sir maile aaja college bata Rs 3000 ko scholarship form bharey, documents submit garna parxa vanya. Tapailai pathauxu ki?",
    country: "Nepal",
  },
];

export default function InputForm({ onAnalyze, loading }: InputFormProps) {
  const [message, setMessage] = useState("");
  const [country, setCountry] = useState<Country>("Nepal");
  const [showSamples, setShowSamples] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const charsLeft = MAX_CHARS - message.length;
  const isNearLimit = charsLeft < 100;
  const isOverLimit = charsLeft < 0;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim() || loading || isOverLimit) return;
    onAnalyze(message.trim(), country);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const loadSample = (sample: SampleMessage) => {
    setMessage(sample.message);
    setCountry(sample.country);
    setShowSamples(false);
  };

  return (
    <form onSubmit={handleSubmit}>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: 8,
        }}
      >
        <button
          type="button"
          onClick={() => setShowSamples(!showSamples)}
          style={{
            background: "none",
            border: `1px solid ${colors.border}`,
            borderRadius: 6,
            padding: "4px 12px",
            fontSize: 12,
            color: colors.textSecondary,
            cursor: "pointer",
          }}
        >
          📋 {showSamples ? "Hide" : "Load sample messages"}
        </button>
      </div>

      {showSamples && (
        <div
          style={{
            background: colors.cardBg,
            border: `1px solid ${colors.border}`,
            borderRadius: 8,
            padding: 8,
            marginBottom: 12,
          }}
        >
          {SAMPLE_MESSAGES.map((sample, i) => (
            <button
              key={i}
              type="button"
              onClick={() => loadSample(sample)}
              style={{
                display: "block",
                width: "100%",
                textAlign: "left",
                background: "none",
                border: "none",
                padding: "8px 12px",
                borderRadius: 4,
                cursor: "pointer",
                fontSize: 13,
                color: colors.textPrimary,
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.background = colors.bgLight;
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.background = "none";
              }}
            >
              <strong>{sample.label}</strong>
              <span
                style={{
                  color: colors.textSecondary,
                  fontSize: 11,
                  marginLeft: 8,
                }}
              >
                ({sample.description})
              </span>
            </button>
          ))}
        </div>
      )}

      <div style={{ position: "relative" }}>
        <textarea
          ref={textareaRef}
          value={message}
          onChange={(e) => {
            if (e.target.value.length <= MAX_CHARS) {
              setMessage(e.target.value);
            }
          }}
          onKeyDown={handleKeyDown}
          placeholder='e.g. "Congratulations! You&#39;ve won NPR 500,000..." or paste any suspicious message'
          rows={5}
          style={{
            width: "100%",
            border: `1px solid ${isOverLimit ? colors.highRisk : isNearLimit ? colors.accentGold : colors.border}`,
            borderRadius: 10,
            fontSize: 15,
            padding: "12px 12px 24px",
            resize: "vertical",
            outline: "none",
            background: colors.cardBg,
            transition: "border-color 0.2s, box-shadow 0.2s",
            fontFamily: "inherit",
          }}
          onFocus={(e) => {
            if (!isOverLimit) {
              e.target.style.borderColor = colors.primaryRed;
              e.target.style.boxShadow = `0 0 0 2px rgba(200, 16, 46, 0.15)`;
            }
          }}
          onBlur={(e) => {
            if (!isOverLimit) {
              e.target.style.borderColor = colors.border;
              e.target.style.boxShadow = "none";
            }
          }}
        />
        <div
          style={{
            position: "absolute",
            bottom: 6,
            right: 10,
            fontSize: 11,
            color: isOverLimit
              ? colors.highRisk
              : isNearLimit
                ? colors.accentGold
                : colors.textSecondary,
            fontWeight: isOverLimit ? 700 : 400,
          }}
        >
          {isOverLimit
            ? `-${Math.abs(charsLeft)} over limit`
            : `${charsLeft} characters remaining`}
        </div>
      </div>

      <div
        style={{
          display: "flex",
          gap: 12,
          marginTop: 12,
          alignItems: "center",
        }}
      >
        <select
          value={country}
          onChange={(e) => setCountry(e.target.value as Country)}
          style={{
            flex: 1,
            padding: "10px 12px",
            borderRadius: 8,
            border: `1px solid ${colors.border}`,
            fontSize: 14,
            background: colors.cardBg,
            color: colors.textPrimary,
            outline: "none",
            cursor: "pointer",
          }}
        >
          {COUNTRIES.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>

        <button
          type="submit"
          disabled={loading || !message.trim() || isOverLimit}
          style={{
            flex: 2,
            padding: "10px 32px",
            border: "none",
            borderRadius: 10,
            fontWeight: 600,
            fontSize: 16,
            cursor:
              loading || !message.trim() || isOverLimit
                ? "not-allowed"
                : "pointer",
            background:
              loading || !message.trim() || isOverLimit
                ? colors.border
                : `linear-gradient(135deg, ${colors.primaryRed}, #A00D24)`,
            color: "#fff",
            transition: "all 0.2s ease",
            opacity: loading || !message.trim() || isOverLimit ? 0.6 : 1,
          }}
          onMouseEnter={(e) => {
            if (!loading && message.trim() && !isOverLimit) {
              e.currentTarget.style.transform = "translateY(-1px)";
              e.currentTarget.style.boxShadow = `0 4px 14px rgba(200, 16, 46, 0.35)`;
            }
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.transform = "translateY(0)";
            e.currentTarget.style.boxShadow = "none";
          }}
        >
          {loading ? (
            <span style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}>
              <span style={{
                display: "inline-block",
                width: 16,
                height: 16,
                border: "2px solid rgba(255,255,255,0.3)",
                borderTopColor: "#fff",
                borderRadius: "50%",
                animation: "spin 0.6s linear infinite",
              }} />
              Analyzing...
            </span>
          ) : (
            "🔍 Analyze Message"
          )}
        </button>
      </div>

      <p
        style={{
          fontSize: 11,
          color: colors.textSecondary,
          marginTop: 6,
          textAlign: "right",
        }}
      >
        Press ⌘+Enter to analyze
      </p>
    </form>
  );
}
