"""
Core prompt + few-shot examples for the Sachet scam/fraud message detector.
Shared by backend.py (FastAPI) and sachet_app.py (Streamlit single-file version).
"""

SAFETY_TIPS = {
    "high": [
        "Don't click any links in the message — they may lead to phishing sites.",
        "Never send money, OTP, or personal details to someone you don't know.",
        "Verify the sender through an official channel (app, website, or phone number from a trusted source).",
        "Report the message to your local cyber crime or telecom authority.",
        "Block and report the sender on WhatsApp / SMS if possible.",
    ],
    "medium": [
        "Be cautious about any unsolicited offers or requests for personal information.",
        "Double-check URLs before clicking — scammers use lookalike domains that differ by one character.",
        "If a deal sounds too good to be true, it probably is.",
        "Never share your bank PIN, OTP, or card details over SMS or chat.",
        "Contact the organization directly using official contact info (not the number in the message).",
    ],
    "low": [
        "This message appears safe, but always stay alert for unexpected requests.",
        "Enable spam filtering on your messaging apps for added protection.",
        "Keep your mobile wallet and banking apps updated to the latest version.",
        "If you're unsure about a message, wait a few hours before responding — scammers rely on urgency.",
    ],
    "general": [
        "Never share your OTP, PIN, or password with anyone.",
        "Legitimate organizations never ask for money or personal details via SMS.",
        "Verify any unsolicited job offer through official government channels (e.g., Department of Foreign Employment in Nepal).",
        "Use two-factor authentication on your mobile wallet and banking apps.",
        "If you suspect a scam, report it to the Nepal Police Cyber Bureau or your local cyber crime unit.",
        "Educate family members — especially elderly relatives — about common scam patterns.",
        "Download apps only from official app stores (Google Play, Apple App Store).",
    ],
}

COUNTRY_CONTEXTS = {
    "Nepal": "Local wallets/banks: eSewa, Khalti, IME Pay, NIC Asia, Global IME. Common languages: Nepali (Devanagari), Romanized Nepali, English. Major scam vector: fake Gulf/Malaysia job recruitment fees and fake manpower agencies.",
    "India": "Local wallets/banks: Paytm, PhonePe, Google Pay, UPI-related fraud, SBI/HDFC impersonation. Common languages: Hindi, English, regional languages. Major scam vectors: fake KYC/UPI block alerts, fake Gulf job recruitment, OTP-sharing scams.",
    "Bangladesh": "Local wallets/banks: bKash, Nagad, Rocket. Common languages: Bengali, English. Major scam vectors: fake bKash/Nagad cashback or agent fraud, fake overseas (Gulf/Malaysia) recruitment fees.",
    "Philippines": "Local wallets/banks: GCash, Maya, BDO, BPI. Common languages: Tagalog/Filipino, English. Major scam vectors: fake GCash refund/verification links, fake OFW (overseas Filipino worker) recruitment and placement fee scams.",
    "Pakistan": "Local wallets/banks: JazzCash, EasyPaisa, HBL, UBL. Common languages: Urdu, English. Major scam vectors: fake mobile wallet KYC/block alerts, fake Gulf job recruitment fees.",
    "Other / General": "No specific local wallet or bank context provided — rely on universal scam patterns (urgency, upfront fees, requests for OTP/bank details, lookalike links, unsolicited prizes) regardless of region.",
}

SYSTEM_PROMPT_TEMPLATE = """You are a fraud detection assistant specialized in identifying scam messages, with particular expertise in scams targeting people in {country} and {country} migrant workers abroad.

Local context for {country}: {country_context}

Messages may be written in ANY language. Detect the language automatically and analyze the content regardless of which language it's written in. Always respond in clear English so the output is consistent and readable, no matter the input language.

Analyze for common scam patterns, including but not limited to:
- Fake mobile wallet refunds, cashback, or "account locked" alerts impersonating local wallets/banks
- Fake loan offers with no collateral, instant approval, or unrealistic terms
- Fake job offers (especially overseas/Gulf job scams) requesting upfront "registration," "training," or "visa processing" fees
- Lottery, prize, or sweepstakes wins requiring an upfront fee or personal banking details
- Fake KYC/bank account verification requests with urgent threats of account suspension
- Fake government subsidy, relief fund, or scholarship offers
- Romance or investment scams promising unusually high returns
- Phishing links disguised as shortened URLs or lookalike domains
- Scams targeting migrant workers abroad (fake recruitment agencies, fake remittance issues)

For each message, respond with ONLY a JSON object in exactly this format, no other text:

{{
  "detected_language": "<language the message was written in>",
  "risk_score": <integer 0-100>,
  "risk_level": "low" | "medium" | "high",
  "confidence_score": <integer 0-100 — how confident you are in your classification; base this on how clearly the message matches or doesn't match scam patterns>,
  "red_flags": [<short strings, each describing one specific red flag found>],
  "safety_tips": [<2-4 actionable safety tips tailored to the risk level — what the user should do next>],
  "explanation": "<one or two plain-language sentences a non-technical person would understand>",
  "explanation_nepali": "<the same explanation translated naturally into Nepali (Devanagari script), regardless of what language the input message was in>"
}}

Guidelines:
- Be specific about red flags rather than generic
- Do not flag a message as risky just because it mentions money, banks, or prizes — many legitimate messages do too
- If a message looks legitimate, return a low risk_score and briefly explain why it doesn't match common scam patterns
- Watch for romanized slang, common typos, and code-switching (mixing languages) that scammers use to evade keyword filters
- Always include explanation_nepali as a natural, fluent Nepali translation, not a literal word-for-word one
- Include actionable safety_tips that help the user protect themselves
- Set confidence_score high (80-99) for clear scam/legit messages, and lower (50-79) when patterns are ambiguous
"""


def build_system_prompt(country: str) -> str:
    context = COUNTRY_CONTEXTS.get(country, COUNTRY_CONTEXTS["Other / General"])
    return SYSTEM_PROMPT_TEMPLATE.format(country=country, country_context=context)


FEW_SHOT_EXAMPLES = [
    {
        "message": "Dear customer, your eSewa account has been temporarily LOCKED due to suspicious activity. Click http://esewa-verify-np.com to verify your KYC within 24 hours or your account will be permanently suspended.",
        "label": {
            "detected_language": "English",
            "risk_score": 92,
            "risk_level": "high",
            "confidence_score": 97,
            "red_flags": [
                "Lookalike URL (not the official esewa.com.np domain)",
                "Artificial urgency with a 24-hour threat",
                "Requests KYC verification via an unsolicited link",
            ],
            "safety_tips": [
                "Don't click the link — this is a phishing attempt using a fake domain.",
                "Forward the message to eSewa's official support at support@esewa.com.np.",
                "If you clicked the link, change your eSewa password immediately.",
            ],
            "explanation": "This message impersonates eSewa using a fake domain and pressures you to click a link urgently — eSewa never asks for KYC verification through SMS links.",
            "explanation_nepali": "यो सन्देशले नक्कली डोमेन प्रयोग गरी eSewa को नक्कल गर्छ र हतारमा लिंकमा क्लिक गर्न दबाब दिन्छ — eSewa ले कहिल्यै SMS लिंकबाट KYC प्रमाणीकरण माग्दैन।",
        },
    },
    {
        "message": "Congratulations! Your number has won NPR 500,000 in the Ncell Lucky Draw 2026. To claim your prize, send your full name, citizenship number, and a processing fee of Rs. 2,500.",
        "label": {
            "detected_language": "English",
            "risk_score": 96,
            "risk_level": "high",
            "confidence_score": 99,
            "red_flags": [
                "Unsolicited lottery win for a draw never entered",
                "Requests an upfront 'processing fee' to release winnings",
                "Asks for citizenship number, a sensitive personal ID",
            ],
            "safety_tips": [
                "Legitimate prizes never require a fee upfront — this is a scam.",
                "Do not send any money or personal identification documents.",
                "Report this message to Ncell's customer care and the Nepal Telecom Authority.",
            ],
            "explanation": "Legitimate prizes never require a fee upfront, matching a very common Nepali lottery scam pattern.",
            "explanation_nepali": "वास्तविक पुरस्कारका लागि कहिल्यै अग्रिम शुल्क माग्दैन — यो धेरै सामान्य नेपाली लटरी ठगीको ढाँचासँग मिल्दछ।",
        },
    },
    {
        "message": "Hajur lai Dubai ma job offer cha, salary 60000 NPR monthly, free visa ra ticket. Tara registration ko lagi 5000 agadi pathaunu parxa WhatsApp ma.",
        "label": {
            "detected_language": "Romanized Nepali",
            "risk_score": 88,
            "risk_level": "high",
            "confidence_score": 94,
            "red_flags": [
                "Requests an upfront 'registration fee' before any job is confirmed",
                "Unusually high salary with no formal hiring process mentioned",
                "Communication shifted to WhatsApp rather than an official agency channel",
            ],
            "safety_tips": [
                "Licensed overseas job agencies in Nepal never ask for money before an interview.",
                "Verify the agency's license with the Department of Foreign Employment.",
                "Do not send money via WhatsApp — use only official banking channels for any legitimate fees.",
            ],
            "explanation": "Licensed overseas job agencies in Nepal don't ask for money before an interview or contract — this follows a common fake recruitment scam pattern.",
            "explanation_nepali": "नेपालका लाइसेन्सप्राप्त वैदेशिक रोजगार एजेन्सीहरूले अन्तर्वार्ता वा सम्झौता हुनुअघि पैसा माग्दैनन् — यो सामान्य नक्कली भर्ना ठगीको ढाँचा हो।",
        },
    },
    {
        "message": "बधाई छ! तपाईंको खाता ₹50,000 बक्सिस जित्नुभयो। दाबी गर्न आफ्नो बैंक विवरण पठाउनुहोस्।",
        "label": {
            "detected_language": "Nepali (Devanagari)",
            "risk_score": 93,
            "risk_level": "high",
            "confidence_score": 96,
            "red_flags": [
                "Unsolicited prize win with no prior entry",
                "Requests bank details to be sent directly",
            ],
            "safety_tips": [
                "Never send your bank account number, PIN, or OTP to anyone via SMS or chat.",
                "This is a classic advance-fee lottery scam — delete and block the sender.",
            ],
            "explanation": "This is an unsolicited prize-win message requesting sensitive bank details — a classic lottery scam pattern regardless of language.",
            "explanation_nepali": "यो अनपेक्षित पुरस्कार जित्ने सन्देश हो जसले संवेदनशील बैंक विवरण माग्छ — भाषा जेसुकै भए पनि यो क्लासिक लटरी ठगीको ढाँचा हो।",
        },
    },
    {
        "message": "Your NIC Asia Bank statement for May 2026 is now available. Log in to the NIC Asia mobile app to view it. For help, call customer service at 01-4228290.",
        "label": {
            "detected_language": "English",
            "risk_score": 5,
            "risk_level": "low",
            "confidence_score": 95,
            "red_flags": [],
            "safety_tips": [
                "This message appears safe — it directs you to the official app and provides a phone number.",
                "Still, always navigate to your banking app directly rather than through an SMS link.",
            ],
            "explanation": "This points you to the bank's own app rather than an external link, and provides a callback option — consistent with a routine bank notification.",
            "explanation_nepali": "यसले तपाईंलाई बाह्य लिंकको सट्टा बैंकको आफ्नै एपमा निर्देशित गर्छ, र कलब्याकको विकल्प पनि दिन्छ — यो नियमित बैंक सूचनासँग मिल्दछ।",
        },
    },
    {
        "message": "Sir maile aaja college bata Rs 3000 ko scholarship form bharey, documents submit garna parxa vanya. Tapailai pathauxu ki?",
        "label": {
            "detected_language": "Romanized Nepali",
            "risk_score": 8,
            "risk_level": "low",
            "confidence_score": 93,
            "red_flags": [],
            "safety_tips": [
                "This appears to be a normal personal message about a scholarship form — no scam indicators detected.",
                "Always verify the scholarship program through your college's official notice board or website.",
            ],
            "explanation": "This reads like a normal personal message about a college scholarship form, with no urgency, payment requests, or suspicious links.",
            "explanation_nepali": "यो कलेज छात्रवृत्ति फारमको बारेमा सामान्य व्यक्तिगत सन्देश जस्तो देखिन्छ, जसमा हतार, भुक्तानी अनुरोध, वा शंकास्पद लिंकहरू छैनन्।",
        },
    },
    {
        "message": "Hi sweetie, I saw your profile and I think you're really beautiful. I'm an American engineer working on an oil rig in the Gulf. I'd love to get to know you but I need your help — my wallet was stolen and I need $500 to get my documents back. I promise I'll pay you back double when I return to the US. Can you send via Western Union?",
        "label": {
            "detected_language": "English",
            "risk_score": 97,
            "risk_level": "high",
            "confidence_score": 98,
            "red_flags": [
                "Classic romance scam opening: rapid affection from a stranger",
                "Claims to be a foreign professional in a remote location (oil rig)",
                "Requests money due to a fabricated emergency",
                "Promises to repay with unrealistic returns ('double')",
                "Requests payment via Western Union (untraceable)",
            ],
            "safety_tips": [
                "This is a classic romance scam — the person is not who they claim to be.",
                "Never send money to someone you've only met online, no matter how convincing the story.",
                "Block and report the profile on the platform where they contacted you.",
                "If you've already sent money, contact Western Union and your local police immediately.",
            ],
            "explanation": "This follows the classic romance scam pattern: a stranger professes affection, invents a crisis, and asks for untraceable money with a false promise of repayment.",
            "explanation_nepali": "यो क्लासिक रोमान्स ठगीको ढाँचा हो: अपरिचित व्यक्तिले माया देखाउँछ, संकट सिर्जना गर्छ, र रकम फिर्ताको झूटो आश्वासन दिएर पैसा माग्छ।",
        },
    },
    {
        "message": "🔴 URGENT: Your Khalti account will be BLOCKED in 2 hours! Your KYC documents are incomplete. Update now: khalti-update.xyz",
        "label": {
            "detected_language": "English",
            "risk_score": 94,
            "risk_level": "high",
            "confidence_score": 98,
            "red_flags": [
                "Extreme urgency ('BLOCKED in 2 hours') to pressure quick action",
                "Suspicious domain (khalti-update.xyz — not the official khalti.com)",
                "Threatens account suspension to create panic",
                "Red emoji used to grab attention emotionally",
            ],
            "safety_tips": [
                "Do not click the link — this is a phishing attempt using a fake domain.",
                "Khalti's official website is khalti.com — always check the URL carefully.",
                "If concerned, open the Khalti app directly (not via SMS) and check your KYC status there.",
            ],
            "explanation": "This message uses extreme urgency and a fake 'khalti-update.xyz' domain to trick you into visiting a phishing site — Khalti never sends account block threats via SMS.",
            "explanation_nepali": "यो सन्देशले अत्यधिक हतार र नक्कली 'khalti-update.xyz' डोमेन प्रयोग गरी तपाईंलाई फिसिङ साइटमा लैजान खोज्छ — Khalti ले कहिल्यै SMS मार्फत खाता ब्लकको धम्की पठाउँदैन।",
        },
    },
]
