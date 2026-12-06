"""FastAPI backend for the Symptom-Based Health Advisory Expert System."""

import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from knowledge_base import evaluate_advisory, get_followups, list_primary_symptoms

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:3001/v1").rstrip("/")
LLM_MODEL = os.getenv("LLM_MODEL", "auto").strip()

app = FastAPI(
    title="Symptom-Based Health Advisory Expert System API",
    version="1.0.0",
    description="Rule-based symptom triage and health advisory API.",
)


class AdviseRequest(BaseModel):
    symptom_id: str = Field(..., description="Primary symptom identifier, e.g. 'fever'")
    followups: list[str] = Field(default_factory=list, description="Selected follow-up symptom IDs")
    severity: str = Field(default="moderate", description="mild | moderate | severe")
    notes: str = Field(default="", description="Optional symptom description")


async def enrich_with_llm(advisory: dict, notes: str) -> str | None:
    """Optionally enrich non-urgent advisory text via an OpenAI-compatible gateway."""
    if not LLM_API_KEY or not LLM_BASE_URL or advisory.get("triage_level") == "urgent":
        return None

    prompt = (
        f"Primary symptom: {advisory['symptom_label']}. "
        f"Triage: {advisory['triage_title']}. "
        f"User notes: {notes.strip() or 'None'}. "
        "Write 2 concise, supportive sentences for an educational health advisory demo. "
        "Remind the user to consult a general doctor and avoid cold water/heavy oily food if febrile. "
        "Do not claim a medical diagnosis."
    )

    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.post(
                f"{LLM_BASE_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {LLM_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": LLM_MODEL,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are an educational symptom-advisory assistant.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                },
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError):
        return None


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(BASE_DIR / "index.html")


@app.get("/styles.css")
def serve_styles() -> FileResponse:
    return FileResponse(BASE_DIR / "styles.css", media_type="text/css")


@app.get("/app.js")
def serve_script() -> FileResponse:
    return FileResponse(BASE_DIR / "app.js", media_type="application/javascript")


@app.get("/api/health")
def health_check() -> dict[str, object]:
    return {
        "status": "ok",
        "engine": "forward-chaining-v1",
        "llm_configured": bool(LLM_API_KEY),
    }


@app.get("/api/symptoms")
def api_symptoms() -> dict[str, list[dict[str, str]]]:
    return {"symptoms": list_primary_symptoms()}


@app.get("/api/followups/{symptom_id}")
def api_followups(symptom_id: str) -> dict:
    data = get_followups(symptom_id)
    if data is None:
        raise HTTPException(status_code=404, detail=f"Unknown symptom '{symptom_id}'")
    return data


@app.post("/api/advise")
async def api_advise(payload: AdviseRequest) -> dict:
    advisory = evaluate_advisory(
        symptom_id=payload.symptom_id,
        selected_followups=payload.followups,
        severity=payload.severity,
        notes=payload.notes,
    )
    llm_note = await enrich_with_llm(advisory, payload.notes)
    if llm_note:
        advisory["assessment"] = f"{advisory['assessment']} {llm_note}"
    return advisory
