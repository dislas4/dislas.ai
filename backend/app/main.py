from datetime import datetime, timezone
from typing import Literal
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .router_engine import route_request

app = FastAPI(title="dislas.ai API", version="0.1.0-mvp")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

RECENT_LOGS: list[dict] = []


class RoutePayload(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=10000)
    threshold: int = Field(default=85, ge=50, le=95)
    eu_only: bool = True
    lang: Literal["fr", "en"] = "fr"


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "dislas-ai-backend", "mode": "simulation"}


@app.post("/route")
def route(payload: RoutePayload) -> dict:
    result = route_request(
        prompt=payload.prompt,
        threshold=payload.threshold,
        eu_only=payload.eu_only,
        lang=payload.lang,
    )
    snippet = " ".join(payload.prompt.strip().split())
    short_task = snippet[:69] + "…" if len(snippet) > 72 else snippet
    RECENT_LOGS.insert(
        0,
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "task": short_task,
            "model_key": result["chosen"]["model_key"],
            "model_label": result["chosen"]["model_label"],
            "cost": result["chosen"]["cost"],
            "reason": result["explanation"],
        },
    )
    del RECENT_LOGS[50:]
    return result


@app.get("/stats")
def stats() -> dict:
    return {
        "period_days": 30,
        "requests_count": 12480,
        "router_cost_eur": 158,
        "baseline_cost_eur": 412,
        "savings_pct": 62,
        "energy_saved_kwh": 7,
        "energy_tolerance_pct": 30,
        "distribution": {"small_pct": 68, "medium_pct": 21, "large_pct": 11},
        "mode": "simulation",
    }


@app.get("/logs")
def logs() -> list[dict]:
    return RECENT_LOGS
