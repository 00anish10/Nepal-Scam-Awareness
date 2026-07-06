import { colors } from "../theme";

export default function Header() {
  return (
    <header
      style={{
        textAlign: "center",
        padding: "32px 0 8px",
      }}
    >
      <div style={{ fontSize: 56, lineHeight: 1, marginBottom: 8 }}>🛡️</div>
      <h1
        style={{
          fontSize: 36,
          fontWeight: 800,
          color: colors.primaryBlue,
          margin: "0 0 4px",
        }}
      >
        सचेत
      </h1>
      <p
        style={{
          fontSize: 14,
          color: colors.textSecondary,
          letterSpacing: 2,
          textTransform: "uppercase",
          margin: "0 0 4px",
        }}
      >
        Sachet — Scam Message Detector
      </p>
      <p
        style={{
          fontSize: 13,
          color: colors.textSecondary,
          margin: 0,
        }}
      >
        Paste a suspicious SMS, WhatsApp, or chat message below to check whether
        it is likely a scam.
      </p>
    </header>
  );
}
