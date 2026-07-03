"""Gate check logic — binary gates that execute before any weighted synthesis.

Direct translation of the Oracle's gate check table from the system design.
If any gate triggers, the affected market is killed immediately.
"""

from __future__ import annotations

from orchestrator.state import AnalysisState, GateResult


def run_gate_checks(state: AnalysisState) -> tuple[bool, list[GateResult], list[str], list[str]]:
    """Execute all binary gate checks against the current analysis state.

    Args:
        state: The current pipeline state with agent reports.

    Returns:
        Tuple of:
            - all_passed: True if ALL gates passed
            - gate_results: List of individual GateResult dicts
            - surviving_markets: Markets that survived all gates
            - killed_markets: Markets killed by gates
    """
    gate_results: list[GateResult] = []
    killed_markets: list[str] = []

    # ── Gate 1: Context Veto ──────────────────────────────────────────
    # Insider Context Risk Score >= 8 → NO BET on that market
    insider = state.get("insider_report")
    if insider and insider.get("structured_score") is not None:
        crs = insider["structured_score"]
        if crs >= 10:
            gate_results.append({
                "gate_name": "CONTEXT_VETO",
                "passed": False,
                "reason": f"Insider Context Risk Score is {crs}/10 (CRITICAL). NO BET on ALL markets.",
                "affected_markets": ["ALL"],
            })
            killed_markets.append("ALL")
        elif crs >= 8:
            gate_results.append({
                "gate_name": "CONTEXT_VETO",
                "passed": False,
                "reason": f"Insider Context Risk Score is {crs}/10 (>= 8 threshold). NO BET.",
                "affected_markets": insider.get("affected_markets") or ["ALL"],
            })
            killed_markets.extend(insider.get("affected_markets") or ["ALL"])
        else:
            gate_results.append({
                "gate_name": "CONTEXT_VETO",
                "passed": True,
                "reason": f"Insider Context Risk Score is {crs}/10 (below 8 threshold).",
                "affected_markets": [],
            })
    else:
        gate_results.append({
            "gate_name": "CONTEXT_VETO",
            "passed": True,
            "reason": "No Insider CRS available — gate not applicable.",
            "affected_markets": [],
        })

    # ── Gate 2: Value Veto ────────────────────────────────────────────
    # Sharp Edge < 5% → NO BET on that market
    sharp = state.get("sharp_report")
    sharp_edge = None
    if sharp and sharp.get("structured_score") is not None:
        sharp_edge = sharp["structured_score"]
        if sharp_edge < 5:
            gate_results.append({
                "gate_name": "VALUE_VETO",
                "passed": False,
                "reason": (
                    f"Sharp Edge is {sharp_edge}% (< 5% threshold). "
                    "A correct prediction at bad odds is a bad bet."
                ),
                "affected_markets": sharp.get("affected_markets") or ["ALL"],
            })
            killed_markets.extend(sharp.get("affected_markets") or ["ALL"])
        else:
            gate_results.append({
                "gate_name": "VALUE_VETO",
                "passed": True,
                "reason": f"Sharp Edge is {sharp_edge}% (>= 5% threshold).",
                "affected_markets": [],
            })
    else:
        gate_results.append({
            "gate_name": "VALUE_VETO",
            "passed": True,
            "reason": "No Sharp Edge available — gate not applicable.",
            "affected_markets": [],
        })

    # ── Gate 3: Trap Veto ─────────────────────────────────────────────
    # Bookmaker Trap Rating >= 8 → NO BET
    bookmaker = state.get("bookmaker_report")
    trap_rating = None
    if bookmaker and bookmaker.get("structured_score") is not None:
        trap_rating = bookmaker["structured_score"]
        if trap_rating >= 8:
            gate_results.append({
                "gate_name": "TRAP_VETO",
                "passed": False,
                "reason": (
                    f"Bookmaker Trap Rating is {trap_rating}/10 (>= 8 threshold). "
                    "Almost certainly a trap."
                ),
                "affected_markets": bookmaker.get("affected_markets") or ["ALL"],
            })
            killed_markets.extend(bookmaker.get("affected_markets") or ["ALL"])
        else:
            gate_results.append({
                "gate_name": "TRAP_VETO",
                "passed": True,
                "reason": f"Bookmaker Trap Rating is {trap_rating}/10 (below 8 threshold).",
                "affected_markets": [],
            })
    else:
        gate_results.append({
            "gate_name": "TRAP_VETO",
            "passed": True,
            "reason": "No Trap Rating available — gate not applicable.",
            "affected_markets": [],
        })

    # ── Gate 4: Trap Kill ─────────────────────────────────────────────
    # Bookmaker TR 5-7 AND Sharp Edge <= 10% → NO BET
    if trap_rating is not None and 5 <= trap_rating <= 7:
        if sharp_edge is not None and sharp_edge <= 10:
            gate_results.append({
                "gate_name": "TRAP_KILL",
                "passed": False,
                "reason": (
                    f"Trap Rating {trap_rating}/10 (suspicious range 5-7) "
                    f"AND Sharp Edge {sharp_edge}% (<= 10%). "
                    "Edge isn't large enough to justify the suspicion."
                ),
                "affected_markets": bookmaker.get("affected_markets") or ["ALL"],
            })
            killed_markets.extend(bookmaker.get("affected_markets") or ["ALL"])
        elif sharp_edge is not None and sharp_edge > 10:
            # Trap Friction — proceed with documented justification
            gate_results.append({
                "gate_name": "TRAP_FRICTION",
                "passed": True,
                "reason": (
                    f"Trap Rating {trap_rating}/10 (suspicious range 5-7) "
                    f"BUT Sharp Edge {sharp_edge}% (> 10%). "
                    "PROCEED — edge justifies the trap risk. Must document justification."
                ),
                "affected_markets": [],
            })

    # ── Determine overall result ──────────────────────────────────────
    all_passed = all(g["passed"] for g in gate_results)

    # Deduplicate killed markets
    killed_set = set()
    for m in killed_markets:
        killed_set.add(m)

    # If "ALL" is in killed markets, everything is dead
    if "ALL" in killed_set:
        surviving = []
        killed_list = ["ALL"]
    else:
        killed_list = sorted(killed_set)
        # Surviving markets = whatever wasn't explicitly killed
        # (we don't have a full market list, so surviving is implicit)
        surviving = []

    return all_passed, gate_results, surviving, killed_list
