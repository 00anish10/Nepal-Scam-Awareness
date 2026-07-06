"""
FastAPI backend for the Sachet scam/fraud message detector.
Uses an LLM (OpenAI-compatible) to classify messages.
"""

import json
import os
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from openai import OpenAI
from pydantic import BaseModel, Field, field_validator

from prompts import FEW_SHOT_EXAMPLES, build_system_prompt, SAFETY_TIPS

load_dotenv()

app = FastAPI(
    title="Sachet — Scam Message Detector",
    description="API that analyzes SMS and chat messages for scam patterns using LLM classification.",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY", "sk-placeholder"),
    base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
MAX_MESSAGE_LENGTH = 3000


class AnalyzeRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=MAX_MESSAGE_LENGTH)
    country: str = Field(default="Nepal", max_length=100)

    @field_validator("message")
    @classmethod
    def message_not_blank(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Message cannot be empty or whitespace only.")
        return stripped


class AnalyzeResponse(BaseModel):
    detected_language: str
    risk_score: int
    risk_level: str
    confidence_score: int
    red_flags: list[str]
    safety_tips: list[str]
    explanation: str
    explanation_nepali: str


class FeedbackRequest(BaseModel):
    message_hash: str
    original_message: str
    reported_risk: str
    user_feedback: str = Field(..., pattern="^(correct|incorrect|unsure)$")


class ErrorResponse(BaseModel):
    detail: str
    code: Optional[str] = None


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(detail=exc.detail, code=f"http_{exc.status_code}").model_dump(),
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            detail="An unexpected error occurred. Please try again later.",
            code="internal_error",
        ).model_dump(),
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest):
    system_prompt = build_system_prompt(req.country)

    few_shot_messages = []
    for ex in FEW_SHOT_EXAMPLES:
        few_shot_messages.append({"role": "user", "content": ex["message"]})
        few_shot_messages.append(
            {"role": "assistant", "content": json.dumps(ex["label"])}
        )

    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                *few_shot_messages,
                {"role": "user", "content": req.message},
            ],
            temperature=0.1,
            response_format={"type": "json_object"},
        )
    except Exception as e:
        print(f"[ERROR] LLM call failed: {e}")
        raise HTTPException(status_code=502, detail=f"LLM call failed. Please check your API key and network connection.")

    raw = resp.choices[0].message.content.strip()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise HTTPException(status_code=502, detail="LLM returned invalid JSON. Please try again.")

    return AnalyzeResponse(
        detected_language=data.get("detected_language", "Unknown"),
        risk_score=data.get("risk_score", 0),
        risk_level=data.get("risk_level", "low"),
        confidence_score=data.get("confidence_score", 85),
        red_flags=data.get("red_flags", []),
        safety_tips=data.get("safety_tips", SAFETY_TIPS.get(data.get("risk_level", "low"), SAFETY_TIPS["low"])),
        explanation=data.get("explanation", ""),
        explanation_nepali=data.get("explanation_nepali", ""),
    )


@app.get("/safety-tips")
async def get_safety_tips(risk_level: Optional[str] = None):
    if risk_level:
        tips = SAFETY_TIPS.get(risk_level.lower(), SAFETY_TIPS["general"])
    else:
        tips = SAFETY_TIPS["general"]
    return {"risk_level": risk_level or "general", "tips": tips}


@app.post("/feedback")
async def submit_feedback(fb: FeedbackRequest):
    print(f"[FEEDBACK] hash={fb.message_hash} reported={fb.reported_risk} feedback={fb.user_feedback}")
    return {"status": "thank_you", "message": "Feedback received. Thank you for helping improve Sachet!"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend:app", host="0.0.0.0", port=8000, reload=True)
