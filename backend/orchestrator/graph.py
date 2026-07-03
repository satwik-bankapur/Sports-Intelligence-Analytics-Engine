"""LangGraph StateGraph pipeline — the full agent orchestration workflow.

This is the centerpiece of the system. It wires all 8 agents into an
automated pipeline using LangGraph's StateGraph:

    Entry → Statistician → Sharp → Insider → Tactician → Pragmatist
         → Bookmaker → Gates → [Oracle Preliminary → DA → Oracle Final] or [NO_EDGE]
"""

from __future__ import annotations

import time
from typing import Any

from langgraph.graph import StateGraph, END

from orchestrator.state import AnalysisState
from orchestrator.gates import run_gate_checks
from agents.statistician import Statistician
from agents.tactician import Tactician
from agents.insider import Insider
from agents.sharp import Sharp
from agents.pragmatist import Pragmatist
from agents.bookmaker import Bookmaker
from agents.oracle import Oracle
from agents.devils_advocate import DevilsAdvocate


# ── Initialize agents (singletons) ────────────────────────────────────

statistician = Statistician()
tactician = Tactician()
insider = Insider()
sharp = Sharp()
pragmatist = Pragmatist()
bookmaker = Bookmaker()
oracle = Oracle()
devils_advocate = DevilsAdvocate()


# ── Helper: Create pipeline event ─────────────────────────────────────

def _event(agent_name: str, status: str, duration: float = 0) -> dict:
    return {
        "agent": agent_name,
        "status": status,
        "timestamp": time.time(),
        "duration": round(duration, 2),
    }


# ── Node functions ─────────────────────────────────────────────────────
# Each node reads from state, runs its agent, and returns a dict of
# state updates. LangGraph merges these updates into the shared state.

def run_statistician(state: AnalysisState) -> dict[str, Any]:
    """Node 1: The Statistician — data, form, probabilities."""
    start = time.time()
    report = statistician.run(state["match_brief"])
    duration = time.time() - start

    events = state.get("pipeline_events", [])
    events.append(_event("The Statistician", "complete", duration))

    return {
        "statistician_report": report,
        "pipeline_events": events,
    }


def run_sharp(state: AnalysisState) -> dict[str, Any]:
    """Node 2: The Sharp — odds, value, line movement.

    Receives the Statistician's probability estimates as context.
    """
    start = time.time()
    context = ""
    stat_report = state.get("statistician_report")
    if stat_report:
        context = stat_report["raw_output"]

    report = sharp.run(state["match_brief"], context)
    duration = time.time() - start

    events = state.get("pipeline_events", [])
    events.append(_event("The Sharp", "complete", duration))

    return {
        "sharp_report": report,
        "pipeline_events": events,
    }


def run_insider(state: AnalysisState) -> dict[str, Any]:
    """Node 3: The Insider — context, injuries, motivation."""
    start = time.time()
    report = insider.run(state["match_brief"])
    duration = time.time() - start

    events = state.get("pipeline_events", [])
    events.append(_event("The Insider", "complete", duration))

    return {
        "insider_report": report,
        "pipeline_events": events,
    }


def run_tactician(state: AnalysisState) -> dict[str, Any]:
    """Node 4: The Tactician — formation clash, tactical mismatches."""
    start = time.time()
    report = tactician.run(state["match_brief"])
    duration = time.time() - start

    events = state.get("pipeline_events", [])
    events.append(_event("The Tactician", "complete", duration))

    return {
        "tactician_report": report,
        "pipeline_events": events,
    }


def run_pragmatist(state: AnalysisState) -> dict[str, Any]:
    """Node 5: The Pragmatist — psychology, dark arts, pressure dynamics."""
    start = time.time()
    report = pragmatist.run(state["match_brief"])
    duration = time.time() - start

    events = state.get("pipeline_events", [])
    events.append(_event("The Pragmatist", "complete", duration))

    return {
        "pragmatist_report": report,
        "pipeline_events": events,
    }


def run_bookmaker(state: AnalysisState) -> dict[str, Any]:
    """Node 6: The Bookmaker — adversarial trap identification."""
    start = time.time()
    context = ""
    sharp_report = state.get("sharp_report")
    if sharp_report:
        context = sharp_report["raw_output"]

    report = bookmaker.run(state["match_brief"], context)
    duration = time.time() - start

    events = state.get("pipeline_events", [])
    events.append(_event("The Bookmaker", "complete", duration))

    return {
        "bookmaker_report": report,
        "pipeline_events": events,
    }


def run_gates(state: AnalysisState) -> dict[str, Any]:
    """Gate Check Node — executes all binary gates before Oracle synthesis."""
    start = time.time()
    all_passed, gate_results, surviving, killed = run_gate_checks(state)
    duration = time.time() - start

    events = state.get("pipeline_events", [])
    events.append(_event("Gate Checks", "complete", duration))

    return {
        "gates_passed": all_passed,
        "gate_results": gate_results,
        "surviving_markets": surviving,
        "killed_markets": killed,
        "pipeline_events": events,
    }


def gate_decision(state: AnalysisState) -> str:
    """Conditional edge: route to Oracle or finalize as NO_EDGE."""
    if state.get("gates_passed", False):
        return "oracle_preliminary"
    return "no_edge"


def run_oracle_preliminary(state: AnalysisState) -> dict[str, Any]:
    """Node 7a: Oracle — preliminary verdict before DA review."""
    start = time.time()

    # Concatenate all specialist reports for the Oracle
    agent_reports = _build_agent_reports_context(state)
    memory_context = state.get("memory_context", "")

    report = oracle.run_preliminary(
        state["match_brief"],
        agent_reports,
        memory_context,
    )
    duration = time.time() - start

    events = state.get("pipeline_events", [])
    events.append(_event("The Oracle (Preliminary)", "complete", duration))

    return {
        "oracle_preliminary": report,
        "pipeline_events": events,
    }


def run_devils_advocate(state: AnalysisState) -> dict[str, Any]:
    """Node 8: Devil's Advocate — build the kill case."""
    start = time.time()

    agent_reports = _build_agent_reports_context(state)
    oracle_prelim = state.get("oracle_preliminary", {})
    oracle_output = oracle_prelim.get("raw_output", "") if oracle_prelim else ""

    report = devils_advocate.run_kill_case(
        state["match_brief"],
        agent_reports,
        oracle_output,
    )
    duration = time.time() - start

    events = state.get("pipeline_events", [])
    events.append(_event("The Devil's Advocate", "complete", duration))

    return {
        "devils_advocate_report": report,
        "pipeline_events": events,
    }


def run_oracle_final(state: AnalysisState) -> dict[str, Any]:
    """Node 7b: Oracle — final verdict after DA rebuttal."""
    start = time.time()

    oracle_prelim = state.get("oracle_preliminary", {})
    oracle_prelim_output = oracle_prelim.get("raw_output", "") if oracle_prelim else ""
    da_report = state.get("devils_advocate_report", {})
    da_output = da_report.get("raw_output", "") if da_report else ""

    report = oracle.run_final(
        state["match_brief"],
        oracle_prelim_output,
        da_output,
    )
    duration = time.time() - start

    # Extract final verdict and confidence from Oracle's output
    verdict = "NO_EDGE"
    confidence = 0.0
    recommended = []

    if report.get("edge_status") == "EDGE_FOUND":
        verdict = "EDGE_FOUND"
    if report.get("structured_score") is not None:
        confidence = report["structured_score"]
    if report.get("affected_markets"):
        recommended = report["affected_markets"]

    events = state.get("pipeline_events", [])
    events.append(_event("The Oracle (Final)", "complete", duration))

    return {
        "oracle_final": report,
        "verdict": verdict,
        "confidence": confidence,
        "recommended_markets": recommended,
        "pipeline_events": events,
    }


def finalize_no_edge(state: AnalysisState) -> dict[str, Any]:
    """Terminal node when gates fail — no edge found."""
    events = state.get("pipeline_events", [])
    events.append(_event("Pipeline", "complete — NO EDGE (gates failed)", 0))

    # Build a summary of which gates killed the analysis
    gate_results = state.get("gate_results", [])
    failures = [g for g in gate_results if not g["passed"]]
    failure_summary = "; ".join(
        f"{g['gate_name']}: {g['reason']}" for g in failures
    )

    return {
        "verdict": "NO_EDGE",
        "confidence": 0.0,
        "recommended_markets": [],
        "error": f"Gates failed: {failure_summary}" if failure_summary else None,
        "pipeline_events": events,
    }


# ── Helper: Build concatenated agent reports ───────────────────────────

def _build_agent_reports_context(state: AnalysisState) -> str:
    """Concatenate all specialist agent reports for Oracle/DA consumption."""
    parts = []
    report_keys = [
        ("statistician_report", "THE STATISTICIAN"),
        ("tactician_report", "THE TACTICIAN"),
        ("insider_report", "THE INSIDER"),
        ("sharp_report", "THE SHARP"),
        ("pragmatist_report", "THE PRAGMATIST"),
        ("bookmaker_report", "THE BOOKMAKER"),
    ]
    for key, label in report_keys:
        report = state.get(key)
        if report and report.get("raw_output"):
            parts.append(f"{'=' * 50}\n{label} REPORT\n{'=' * 50}\n{report['raw_output']}")
    return "\n\n".join(parts)


# ── Build the StateGraph ───────────────────────────────────────────────

def build_pipeline() -> StateGraph:
    """Construct and compile the full analysis pipeline.

    Returns a compiled LangGraph that can be invoked with an AnalysisState.
    """
    workflow = StateGraph(AnalysisState)

    # Add nodes (names must not conflict with state keys)
    workflow.add_node("agent_statistician", run_statistician)
    workflow.add_node("agent_sharp", run_sharp)
    workflow.add_node("agent_insider", run_insider)
    workflow.add_node("agent_tactician", run_tactician)
    workflow.add_node("agent_pragmatist", run_pragmatist)
    workflow.add_node("agent_bookmaker", run_bookmaker)
    workflow.add_node("check_gates", run_gates)
    workflow.add_node("agent_oracle_prelim", run_oracle_preliminary)
    workflow.add_node("agent_da", run_devils_advocate)
    workflow.add_node("agent_oracle_final", run_oracle_final)
    workflow.add_node("finalize_no_edge", finalize_no_edge)

    # Define edges (execution order)
    workflow.set_entry_point("agent_statistician")
    workflow.add_edge("agent_statistician", "agent_sharp")
    workflow.add_edge("agent_sharp", "agent_insider")
    workflow.add_edge("agent_insider", "agent_tactician")
    workflow.add_edge("agent_tactician", "agent_pragmatist")
    workflow.add_edge("agent_pragmatist", "agent_bookmaker")
    workflow.add_edge("agent_bookmaker", "check_gates")

    # Conditional branching at gates
    workflow.add_conditional_edges(
        "check_gates",
        gate_decision,
        {
            "oracle_preliminary": "agent_oracle_prelim",
            "no_edge": "finalize_no_edge",
        },
    )

    # Oracle → DA → Oracle Final → END
    workflow.add_edge("agent_oracle_prelim", "agent_da")
    workflow.add_edge("agent_da", "agent_oracle_final")
    workflow.add_edge("agent_oracle_final", END)
    workflow.add_edge("finalize_no_edge", END)

    return workflow.compile()


# Pre-compiled pipeline instance
analysis_pipeline = build_pipeline()
