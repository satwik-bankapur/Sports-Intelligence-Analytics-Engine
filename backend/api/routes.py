"""API routes for the Sports Intelligence System."""

from __future__ import annotations

import uuid
import time
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from orchestrator.graph import analysis_pipeline
from orchestrator.state import AnalysisState


router = APIRouter(prefix="/api", tags=["analysis"])


# ── Request/Response Models ────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    """Request body for triggering a match analysis."""

    match_brief: str
    home_team: str
    away_team: str
    competition: str = ""
    match_date: str = ""
    venue: str = ""
    odds: dict = {}
    memory_context: str = ""

    class Config:
        json_schema_extra = {
            "example": {
                "match_brief": (
                    "MATCH: Barcelona vs Real Madrid\n"
                    "COMPETITION: La Liga\n"
                    "DATE: 2026-10-26\n"
                    "VENUE: Camp Nou, Barcelona\n"
                    "CURRENT ODDS: Barcelona Win: 2.10 | Draw: 3.40 | "
                    "Real Madrid Win: 3.20 | O2.5: 1.85 | BTTS: 1.70\n"
                ),
                "home_team": "Barcelona",
                "away_team": "Real Madrid",
                "competition": "La Liga",
                "match_date": "2026-10-26",
                "venue": "Camp Nou, Barcelona",
                "odds": {
                    "home_win": 2.10,
                    "draw": 3.40,
                    "away_win": 3.20,
                    "over_2_5": 1.85,
                    "btts": 1.70,
                },
            }
        }


class AnalysisResponse(BaseModel):
    """Response from a completed analysis."""

    analysis_id: str
    verdict: str
    confidence: float
    recommended_markets: list[str]
    gates_passed: bool
    gate_results: list[dict]
    killed_markets: list[str]
    agent_reports: dict
    pipeline_events: list[dict]
    duration_seconds: float
    error: Optional[str] = None


# ── In-memory analysis store (will be replaced by database in Phase 5)
_analyses: dict[str, dict] = {}


# ── Routes ─────────────────────────────────────────────────────────────

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_match(request: AnalyzeRequest):
    """Trigger the full multi-agent analysis pipeline for a match.

    This runs all 8 agents sequentially through the LangGraph pipeline:
    Statistician → Sharp → Insider → Tactician → Pragmatist → Bookmaker
    → Gates → [Oracle → DA → Oracle Final] or [NO_EDGE]
    """
    analysis_id = str(uuid.uuid4())[:8]

    # Build initial state
    initial_state: AnalysisState = {
        "match_brief": request.match_brief,
        "home_team": request.home_team,
        "away_team": request.away_team,
        "competition": request.competition,
        "match_date": request.match_date,
        "venue": request.venue,
        "odds": request.odds,
        "memory_context": request.memory_context or None,
        "memory_flags": [],
        "pipeline_events": [],
    }

    start = time.time()

    try:
        # Run the full pipeline
        result = analysis_pipeline.invoke(initial_state)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Pipeline execution failed: {str(e)}",
        )

    duration = round(time.time() - start, 2)

    # Build response
    response = AnalysisResponse(
        analysis_id=analysis_id,
        verdict=result.get("verdict", "NO_EDGE"),
        confidence=result.get("confidence", 0.0),
        recommended_markets=result.get("recommended_markets", []),
        gates_passed=result.get("gates_passed", False),
        gate_results=result.get("gate_results", []),
        killed_markets=result.get("killed_markets", []),
        agent_reports={
            "statistician": result.get("statistician_report"),
            "tactician": result.get("tactician_report"),
            "insider": result.get("insider_report"),
            "sharp": result.get("sharp_report"),
            "pragmatist": result.get("pragmatist_report"),
            "bookmaker": result.get("bookmaker_report"),
            "oracle_preliminary": result.get("oracle_preliminary"),
            "devils_advocate": result.get("devils_advocate_report"),
            "oracle_final": result.get("oracle_final"),
        },
        pipeline_events=result.get("pipeline_events", []),
        duration_seconds=duration,
        error=result.get("error"),
    )

    # Store for later retrieval
    _analyses[analysis_id] = response.model_dump()

    return response


@router.get("/analysis/{analysis_id}")
async def get_analysis(analysis_id: str):
    """Retrieve a completed analysis by ID."""
    if analysis_id not in _analyses:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return _analyses[analysis_id]


@router.get("/history")
async def get_history():
    """List all past analyses."""
    return {
        "count": len(_analyses),
        "analyses": [
            {
                "id": aid,
                "verdict": a["verdict"],
                "confidence": a["confidence"],
                "duration": a["duration_seconds"],
            }
            for aid, a in _analyses.items()
        ],
    }
