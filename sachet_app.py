"""
Streamlit frontend for the Sachet scam/fraud message detector.
Connects to the FastAPI backend (or runs standalone).
"""

import hashlib
import json
import os
from datetime import datetime

import httpx
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

from prompts import FEW_SHOT_EXAMPLES, build_system_prompt, SAFETY_TIPS

load_dotenv()

# ── Color Palette ─────────────────────────────────────────────────────
COLORS = {
    "primary_red": "#C8102E",
    "primary_blue": "#1A3A5C",
    "accent_gold": "#F5A623",
    "bg_light": "#F0F2F6",
    "card_bg": "#FFFFFF",
    "high_risk": "#D32F2F",
    "medium_risk": "#F57C00",
    "low_risk": "#388E3C",
    "text_primary": "#1A1A2E",
    "text_secondary": "#6B7280",
    "border": "#E5E7EB",
}

RISK_COLORS = {
    "high": COLORS["high_risk"],
    "medium": COLORS["medium_risk"],
    "low": COLORS["low_risk"],
}

SAMPLE_MESSAGES = [
    {
        "label": "⚠️ Fake Khalti phishing",
        "message": "🔴 URGENT: Your Khalti account will be BLOCKED in 2 hours! Your KYC documents are incomplete. Update now: khalti-update.xyz",
        "country": "Nepal",
    },
    {
        "label": "💼 Gulf job scam",
        "message": "Hajur lai Dubai ma job offer cha, salary 60000 NPR monthly, free visa ra ticket. Tara registration ko lagi 5000 agadi pathaunu parxa WhatsApp ma.",
        "country": "Nepal",
    },
    {
        "label": "🎁 Lottery scam",
        "message": "Congratulations! Your number has won NPR 500,000 in the Ncell Lucky Draw 2026. To claim your prize, send your full name, citizenship number, and a processing fee of Rs. 2,500.",
        "country": "Nepal",
    },
    {
        "label": "💘 Romance scam",
        "message": "Hi sweetie, I saw your profile and I think you're really beautiful. I'm an American engineer working on an oil rig. My wallet was stolen and I need $500 to get my documents back. Can you send via Western Union?",
        "country": "Other / General",
    },
    {
        "label": "✅ Safe bank notification",
        "message": "Your NIC Asia Bank statement for May 2026 is now available. Log in to the NIC Asia mobile app to view it. For help, call customer service at 01-4228290.",
        "country": "Nepal",
    },
]

MAX_MESSAGE_LENGTH = 3000


def call_llm(message: str, country: str) -> dict:
    """Call the LLM directly (standalone mode — no backend needed)."""
    system_prompt = build_system_prompt(country)
    few_shot_messages = []
    for ex in FEW_SHOT_EXAMPLES:
        few_shot_messages.append({"role": "user", "content": ex["message"]})
        few_shot_messages.append(
            {"role": "assistant", "content": json.dumps(ex["label"])}
        )

    client = OpenAI(
        api_key=os.getenv("LLM_API_KEY", "sk-placeholder"),
        base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"),
    )
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            *few_shot_messages,
            {"role": "user", "content": message},
        ],
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    return json.loads(resp.choices[0].message.content.strip())


def call_backend(message: str, country: str, base_url: str) -> dict:
    """Call the FastAPI backend."""
    url = f"{base_url.rstrip('/')}/analyze"
    resp = httpx.post(url, json={"message": message, "country": country}, timeout=60)
    resp.raise_for_status()
    return resp.json()


def render_risk_indicator(score: int, level: str):
    """Render a colored gauge showing the risk level."""
    color = RISK_COLORS.get(level, COLORS["text_secondary"])

    bar_html = f"""
    <div style="
        width: 100%;
        height: 12px;
        background: {COLORS['bg_light']};
        border-radius: 6px;
        overflow: hidden;
        margin: 8px 0;
    ">
        <div style="
            width: {score}%;
            height: 100%;
            background: {color};
            border-radius: 6px;
            transition: width 0.5s ease;
        "></div>
    </div>
    """
    st.markdown(bar_html, unsafe_allow_html=True)


def render_result(data: dict):
    """Display the analysis result with styled cards."""
    level = data.get("risk_level", "low")
    score = data.get("risk_score", 0)
    confidence = data.get("confidence_score", 85)
    color = RISK_COLORS.get(level, COLORS["text_secondary"])

    level_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(level, "⚪")

    # ── Risk header card ──
    st.markdown(
        f"""
    <div style="
        background: {COLORS['card_bg']};
        border: 1px solid {COLORS['border']};
        border-left: 5px solid {color};
        border-radius: 10px;
        padding: 20px;
        margin: 16px 0 8px;
    ">
        <div style="display: flex; align-items: center; gap: 12px;">
            <span style="font-size: 32px;">{level_icon}</span>
            <div>
                <span style="
                    font-size: 14px;
                    color: {COLORS['text_secondary']};
                    text-transform: uppercase;
                    letter-spacing: 1px;
                ">{level} Risk</span>
                <div style="font-size: 28px; font-weight: 700; color: {color};">
                    {score}/100
                </div>
            </div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    render_risk_indicator(score, level)

    # ── Confidence ──
    confidence_color = "#388E3C" if confidence >= 80 else "#F57C00" if confidence >= 50 else "#F5A623"
    st.markdown(
        f"""
    <div style="
        display: flex;
        justify-content: flex-end;
        font-size: 11px;
        color: {confidence_color};
        margin-bottom: 8px;
    ">
        Model confidence: {confidence}%
    </div>
    """,
        unsafe_allow_html=True,
    )

    # ── Detected language ──
    lang = data.get("detected_language", "Unknown")
    st.markdown(
        f"""
    <div style="
        display: inline-block;
        background: {COLORS['bg_light']};
        border-radius: 6px;
        padding: 4px 12px;
        font-size: 13px;
        color: {COLORS['text_secondary']};
        margin-bottom: 16px;
    ">
        🌐 Detected language: <strong>{lang}</strong>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # ── Red flags ──
    red_flags = data.get("red_flags", [])
    if red_flags:
        st.markdown("#### 🚩 Red Flags")
        for flag in red_flags:
            st.markdown(
                f"""
        <div style="
            background: rgba(211, 47, 47, 0.06);
            border-left: 3px solid {COLORS['high_risk']};
            border-radius: 4px;
            padding: 8px 12px;
            margin: 4px 0;
            font-size: 14px;
        ">
            {flag}
        </div>
        """,
                unsafe_allow_html=True,
            )

    # ── Safety Tips ──
    safety_tips = data.get("safety_tips", [])
    if safety_tips:
        st.markdown("#### 🛡️ Safety Tips")
        for tip in safety_tips:
            st.markdown(
                f"""
        <div style="
            background: rgba(211, 47, 47, 0.04);
            border-left: 3px solid {color};
            border-radius: 4px;
            padding: 8px 12px;
            margin: 4px 0;
            font-size: 14px;
        ">
            {tip}
        </div>
        """,
                unsafe_allow_html=True,
            )

    # ── Explanations ──
    st.markdown("#### 📝 Explanation")
    st.markdown(
        f"""
    <div style="
        background: {COLORS['card_bg']};
        border: 1px solid {COLORS['border']};
        border-radius: 8px;
        padding: 14px;
        font-size: 14px;
        line-height: 1.6;
    ">
        {data.get('explanation', '')}
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.markdown("#### 🇳🇵 नेपालीमा व्याख्या")
    st.markdown(
        f"""
    <div style="
        background: {COLORS['card_bg']};
        border: 1px solid {COLORS['border']};
        border-radius: 8px;
        padding: 14px;
        font-size: 14px;
        line-height: 1.6;
    ">
        {data.get('explanation_nepali', '')}
    </div>
    """,
        unsafe_allow_html=True,
    )

    # ── Feedback ──
    message_hash = hashlib.sha256(
        json.dumps(data, sort_keys=True).encode()
    ).hexdigest()[:12]

    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("👍 Yes — Correct", key=f"fb_correct_{message_hash}", use_container_width=True):
            st.success("Thank you for your feedback!")
    with col2:
        if st.button("👎 No — Incorrect", key=f"fb_incorrect_{message_hash}", use_container_width=True):
            st.success("Thank you for your feedback!")
    with col3:
        if st.button("🤷 Not sure", key=f"fb_unsure_{message_hash}", use_container_width=True):
            st.info("Thanks! Your feedback helps us improve.")


def main():
    st.set_page_config(
        page_title="Sachet — Scam Message Detector",
        page_icon="🛡️",
        layout="centered",
        initial_sidebar_state="collapsed",
    )

    # ── Custom CSS ──
    st.markdown(
        f"""
    <style>
        .stApp {{
            background-color: {COLORS['bg_light']};
        }}
        .main > div {{
            max-width: 720px;
            margin: 0 auto;
        }}
        #MainMenu, header, footer {{
            display: none;
        }}
        h1, h2, h3, h4 {{
            color: {COLORS['text_primary']} !important;
            font-weight: 700 !important;
        }}
        .stTextArea textarea {{
            border: 1px solid {COLORS['border']};
            border-radius: 10px;
            font-size: 15px;
            padding: 12px;
            background: {COLORS['card_bg']};
        }}
        .stTextArea textarea:focus {{
            border-color: {COLORS['primary_red']};
            box-shadow: 0 0 0 2px rgba(200, 16, 46, 0.15);
        }}
        .stSelectbox div[data-baseweb="select"] {{
            border-radius: 8px;
            border-color: {COLORS['border']};
        }}
        .stButton button {{
            background: linear-gradient(135deg, {COLORS['primary_red']}, #A00D24);
            color: white;
            border: none;
            border-radius: 10px;
            padding: 10px 32px;
            font-weight: 600;
            font-size: 16px;
            transition: all 0.2s ease;
        }}
        .stButton button:hover {{
            transform: translateY(-1px);
            box-shadow: 0 4px 14px rgba(200, 16, 46, 0.35);
        }}
        .stButton button:active {{
            transform: translateY(0);
        }}
        .stSpinner > div {{
            border-color: {COLORS['primary_red']} !important;
        }}
        hr {{
            border-color: {COLORS['border']};
            margin: 24px 0;
        }}
        div[data-testid="stExpander"] {{
            border: 1px solid {COLORS['border']};
            border-radius: 8px;
        }}
    </style>
    """,
        unsafe_allow_html=True,
    )

    # ── Header ──
    st.markdown(
        f"""
    <div style="text-align: center; padding: 32px 0 8px 0;">
        <div style="font-size: 56px; line-height: 1; margin-bottom: 8px;">🛡️</div>
        <h1 style="font-size: 36px; font-weight: 800; color: {COLORS['primary_blue']}; margin: 0 0 4px 0;">सचेत</h1>
        <p style="font-size: 14px; color: {COLORS['text_secondary']}; letter-spacing: 2px; text-transform: uppercase; margin: 0 0 4px 0;">Sachet — Scam Message Detector</p>
        <p style="font-size: 13px; color: {COLORS['text_secondary']}; margin: 0;">
            Paste a suspicious SMS, WhatsApp, or chat message below to check whether it is likely a scam.
        </p>
    </div>
    <hr>
    """,
        unsafe_allow_html=True,
    )

    # ── Sample messages ──
    with st.expander("📋 Load a sample message to test"):
        for sample in SAMPLE_MESSAGES:
            if st.button(
                sample["label"],
                key=f"sample_{sample['label']}",
                use_container_width=True,
            ):
                st.session_state["sample_message"] = sample["message"]
                st.session_state["sample_country"] = sample["country"]
                st.rerun()

    # ── Input area ──
    col1, col2 = st.columns([3, 1])
    with col1:
        default_message = st.session_state.get("sample_message", "")
        message = st.text_area(
            "Paste message to analyze",
            value=default_message,
            placeholder="e.g. Congratulations! You've won NPR 500,000...",
            height=120,
            label_visibility="collapsed",
            max_chars=MAX_MESSAGE_LENGTH,
        )

        # Character count
        chars_left = MAX_MESSAGE_LENGTH - len(message)
        if chars_left < 100:
            st.caption(
                f":{'red' if chars_left < 0 else 'orange'}[{chars_left} characters remaining]"
            )
        else:
            st.caption(f"{chars_left} characters remaining")

    with col2:
        default_country = st.session_state.get("sample_country", "Nepal")
        country_idx = ["Nepal", "India", "Bangladesh", "Philippines", "Pakistan", "Other / General"].index(default_country) if default_country in ["Nepal", "India", "Bangladesh", "Philippines", "Pakistan", "Other / General"] else 0
        country = st.selectbox(
            "Your country",
            options=["Nepal", "India", "Bangladesh", "Philippines", "Pakistan", "Other / General"],
            index=country_idx,
        )

    analyze_btn = st.button("🔍 Analyze Message", type="primary", use_container_width=True)

    # ── Analysis ──
    if analyze_btn:
        if not message.strip():
            st.error("Please enter a message to analyze.")
            st.stop()

        if len(message) > MAX_MESSAGE_LENGTH:
            st.error(f"Message is too long. Maximum {MAX_MESSAGE_LENGTH} characters.")
            st.stop()

        with st.spinner("Analyzing message..."):
            try:
                backend_url = os.getenv("BACKEND_URL", "")
                if backend_url:
                    data = call_backend(message, country, backend_url)
                else:
                    data = call_llm(message, country)
            except Exception as e:
                st.error(f"Analysis failed: {e}")
                st.stop()

        st.markdown("<hr>", unsafe_allow_html=True)
        render_result(data)

        # Store in session history
        if "history" not in st.session_state:
            st.session_state["history"] = []
        st.session_state["history"].insert(
            0,
            {
                "message": message[:100],
                "risk_level": data.get("risk_level"),
                "risk_score": data.get("risk_score"),
                "timestamp": datetime.now().isoformat(),
            },
        )
        st.session_state["history"] = st.session_state["history"][:20]

    # ── History ──
    if "history" in st.session_state and st.session_state["history"]:
        st.markdown("---")
        st.markdown("#### 📜 Recent Analyses")
        for entry in st.session_state["history"]:
            level = entry.get("risk_level", "low")
            score = entry.get("risk_score", 0)
            color = RISK_COLORS.get(level, COLORS["text_secondary"])
            icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(level, "⚪")
            st.markdown(
                f"""
            <div style="
                display: flex;
                align-items: center;
                gap: 10px;
                background: {COLORS['card_bg']};
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
                padding: 8px 14px;
                margin: 4px 0;
                font-size: 13px;
            ">
                <span>{icon}</span>
                <span style="flex: 1; color: {COLORS['text_primary']};">{entry['message']}</span>
                <span style="font-weight: 700; color: {color};">{score}/100</span>
            </div>
            """,
                unsafe_allow_html=True,
            )

        if st.button("🗑️ Clear history"):
            st.session_state["history"] = []
            st.rerun()

    # ── Footer ──
    st.markdown(
        f"""
    <hr>
    <p style="text-align: center; font-size: 12px; color: {COLORS['text_secondary']};">
        सचेत · Sachet · Built for the Nepal Scam Awareness Hackathon 2026
    </p>
    """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
