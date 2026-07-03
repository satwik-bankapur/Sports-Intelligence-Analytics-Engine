"""Shared state schema for the LangGraph analysis pipeline."""

from __future__ import annotations

from typing import TypedDict, Optional


class AgentReport(TypedDict, total=False):
    """Structured output from a single agent."""

    agent_name: str
    weight: float
    raw_output: str

    # Structured scores (each agent fills its relevant fields)
    structured_score: Optional[float]
    edge_status: Optional[str]  # PRICED_IN / GENUINE_EDGE
    classification: Optional[str]  # SHARP / SQUARE / NEUTRAL
    direction: Optional[str]  # Which team benefits
    affected_markets: Optional[list[str]]
    match_context: Optional[str]  # Standard League / Knockout / Final / etc.


class GateResult(TypedDict):
    """Result of a single gate check."""

    gate_name: str
    passed: bool
    reason: str
    affected_markets: list[str]


class AnalysisState(TypedDict, total=False):
    """Full state that flows through the LangGraph pipeline.

    Each node reads from and writes to this shared state.
    Fields use `total=False` so nodes only need to set their own fields.
    """

    # ── Input ──────────────────────────────────────────────────────────
    match_brief: str
    home_team: str
    away_team: str
    competition: str
    match_date: str
    venue: str
    odds: dict

    # ── Agent Reports (filled sequentially) ────────────────────────────
    statistician_report: Optional[AgentReport]
    tactician_report: Optional[AgentReport]
    insider_report: Optional[AgentReport]
    sharp_report: Optional[AgentReport]
    pragmatist_report: Optional[AgentReport]
    bookmaker_report: Optional[AgentReport]

    # ── Gate Results ───────────────────────────────────────────────────
    gate_results: list[GateResult]
    gates_passed: bool
    surviving_markets: list[str]
    killed_markets: list[str]

    # ── Oracle ─────────────────────────────────────────────────────────
    oracle_preliminary: Optional[AgentReport]
    devils_advocate_report: Optional[AgentReport]
    oracle_final: Optional[AgentReport]

    # ── Final Verdict ──────────────────────────────────────────────────
    verdict: str  # EDGE_FOUND / NO_EDGE
    confidence: float  # 0.0 - 10.0
    recommended_markets: list[str]

    # ── Memory Context ─────────────────────────────────────────────────
    memory_context: Optional[str]
    memory_flags: list[str]

    # ── Pipeline Metadata ──────────────────────────────────────────────
    pipeline_events: list[dict]  # For WebSocket streaming
    error: Optional[str]
