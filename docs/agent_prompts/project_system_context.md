# 🔮 Multi-Agent Football Betting System V2 — Complete Context

This document provides the complete context, architecture, and methodology of the V2 multi-agent football betting system. It is designed to be fed to an LLM so it can understand the system's mechanics, the distinct roles of the specialized agents, and the overall workflow for generating betting predictions.

## 1. System Overview

The system consists of 7 distinct AI personas (specialists and gates) that work together to analyze football matches, plus a Coordinator (The Oracle). The goal of this system is **not to predict outcomes, but to find edge and kill bad bets**. It is designed as an adversarial gauntlet.

The agents and their weights:
1. **The Statistician (18%)** - Data, form, and edge-finding.
2. **The Tactician (18%)** - Exploitable tactical mismatches.
3. **The Insider (20%)** - Context, motivation, injuries, and information asymmetry.
4. **The Sharp (20%)** - Odds, value, reverse line movement, and liquidity/timing.
5. **The Pragmatist (12%)** - Psychology, dark arts, and in-game state changes (losing/winning scenarios).
6. **The Bookmaker (12%)** - Adversarial trap identification.
7. **The Oracle (Coordinator)** - Enforces gates, synthesizes reports, applies memory restrictions.
8. **The Devil's Advocate (GATE)** - Bet killer. Has ZERO weight. Sole job is to construct the strongest case against recommended bets.

---

## 2. Structured Output Contracts

Each agent is required to produce a specific structured output (usually a numerical score) that The Oracle uses mathematically. Narrative without numbers is discarded.

*   **Statistician:** Probability adjustments (%) + `[PRICED IN / GENUINE EDGE]` tags.
*   **Tactician:** `Tactical Mismatch Score (1-10)` + Direction + Affected Markets.
*   **Insider:** `Context Risk Score (1-10)`. (Score ≥ 8 = Veto)
*   **Sharp:** `Edge %` + `[SHARP/SQUARE/NEUTRAL]` classification. (Edge < 5% = Veto)
*   **Pragmatist:** `Pressure Edge Score (1-10)` + Direction.
*   **Bookmaker:** `Trap Rating (1-10)`. (Rating ≥ 8 = Veto)
*   **Devil's Advocate:** Kill Case with `[DATA]` and `[NARRATIVE]` tagged objections.

---

## 3. The Oracle's Binary Gates

Before any weighted synthesis occurs, The Oracle enforces binary gates. If a bet fails a gate, it dies.

1.  **Context Veto:** Insider Context Risk Score ≥ 8 → NO BET.
2.  **Value Veto:** Sharp Edge < 5% → NO BET.
3.  **Trap Veto:** Bookmaker Trap Rating ≥ 8 → NO BET.
4.  **Trap Kill:** Bookmaker Trap Rating 5-7 AND Sharp Edge ≤ 10% → NO BET.
5.  **Trap Friction:** Bookmaker Trap Rating 5-7 AND Sharp Edge > 10% → Must document why edge justifies risk.
6.  **Parlay Buffer:** Apply -20% house edge buffer to every leg's probability. If any leg's edge drops <0%, parlay dies.

---

## 4. The Memory Log (`memory_log.md`)

The system's feedback loop tracks every prediction. The Oracle reads this *before* analyzing a match.

**Memory Log Rules:**
*   **Stratification:** Sample sizes must be stratified by competition tier + match context. (e.g., "Over 2.5 in PL home games").
*   **Sample Size Rule:** Requires **30+ stratified instances** before applying a modifier. If <30, output "INSUFFICIENT DATA".
*   **Memory Restriction:** If a stratified market has <40% hit rate, it is RESTRICTED and requires a 3-agent supermajority to proceed.

---

## 5. The Devil's Advocate Rebuttal Rubric

After The Oracle produces a preliminary verdict, The Devil's Advocate attacks it. The Oracle must then rebut the attack to output a final verdict.

*   **`[DATA]` Objections:** Irrebuttable. If a number fails a threshold, the bet dies.
*   **`[NARRATIVE]` Objections:** Must be countered with specific evidence cited from one of the specialist reports. If no specific evidence exists to counter it, the bet dies.

---

## 6. The Step-by-Step Workflow

1. **Prepare Match Brief:** Teams, odds, line movement, news, context.
2. **Run Specialists:** Statistician, Sharp, Insider, Tactician, Pragmatist, Bookmaker.
3. **Run Oracle (Preliminary):** Oracle enforces gates and synthesizes passing bets.
4. **Run Devil's Advocate:** DA builds kill cases against the preliminary bets.
5. **Run Oracle (Final):** Oracle applies rebuttal rubric and delivers the final betting card.
