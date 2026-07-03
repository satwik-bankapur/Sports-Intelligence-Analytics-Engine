# 🔮 MULTI-AGENT BETTING SYSTEM V2 — WORKFLOW GUIDE

## OVERVIEW

You have 8 agents that work together to analyze football matches for betting value. The system is designed to **earn the right to output a bet** — every structural decision makes it harder, not easier, to place a bet. Walking away with zero bets IS a successful session.

```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ STATISTICIAN │  │  TACTICIAN   │  │   INSIDER    │  │    SHARP     │  │ PRAGMATIST   │
│   (Data)     │  │ (Mismatches) │  │  (Context)   │  │(Value+Lines) │  │ (Psychology) │
│   18%        │  │   18%        │  │   20%        │  │   20%        │  │   12%        │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │                 │                 │
       └─────────────────┴────────┬────────┴─────────────────┴─────────────────┘
                                  │
                          ┌───────▼───────┐
                          │  BOOKMAKER    │
                          │ (Trap Rating) │
                          │   12%         │
                          └───────┬───────┘
                                  │
                          ┌───────▼───────┐
                          │  THE ORACLE   │
                          │ (Coordinator) │
                          │ + GATE CHECKS │
                          │ + MEMORY LOG  │
                          └───────┬───────┘
                                  │
                          ┌───────▼───────┐
                          │ DEVIL'S       │
                          │ ADVOCATE      │
                          │ (GATE ONLY)   │
                          └───────┬───────┘
                                  │
                          ┌───────▼───────┐
                          │ FINAL VERDICT │
                          │ (or NO BET)   │
                          └───────────────┘
```

---

## STEP-BY-STEP WORKFLOW

### BEFORE THE MATCH (2-3 hours before kickoff ideally)

#### Step 1: Prepare the Match Brief
Write a short brief with the essential info for all agents:

```
MATCH: [Team A] vs [Team B]
COMPETITION: [League/Cup]
DATE: [Date and kickoff time]
VENUE: [Stadium, City]
CURRENT ODDS: [Team A Win: X.XX | Draw: X.XX | Team B Win: X.XX | O2.5: X.XX | BTTS: X.XX]
LINE MOVEMENT: [Opening odds vs current odds, if known]
KNOWN TEAM NEWS: [Any confirmed injuries/absences]
CONTEXT: [League position, what each team is playing for]
LINEUPS: [If available — paste confirmed starting XIs]
```

#### Step 2: Run Agent 1 — The Statistician
- Open a new chat or conversation
- Paste the Statistician system prompt (from `01_the_statistician.md`)
- Paste the Match Brief
- Say: "Analyze this match. Focus on edge-finding — what stats are NOT being discussed?"
- **Copy the full output.** Save it.

#### Step 3: Run Agent 2 — The Sharp
- Open a new chat
- Paste the Sharp system prompt (from `04_the_sharp.md`)
- Paste the Match Brief WITH the odds AND the Statistician's probability estimates
- Say: "Analyze the value in these markets. Classify every market as sharp-side or square-side. Check for reverse line movement."
- **Copy the full output.** Save it.

#### Step 4: Run Agent 3 — The Insider
- Open a new chat
- Paste the Insider system prompt (from `03_the_insider.md`)
- Paste the Match Brief (include lineups if available)
- Say: "Give me the full context report with a Context Risk Score. Focus on what's NOT being priced in."
- **Copy the full output.** Save it.

#### Step 5: Run Agent 4 — The Tactician
- Open a new chat
- Paste the Tactician system prompt (from `02_the_tactician.md`)
- Paste the Match Brief
- Say: "Analyze this tactical matchup. Assign a Tactical Mismatch Score with direction and affected markets."
- **Copy the full output.** Save it.

#### Step 6: Run Agent 5 — The Pragmatist
- Open a new chat
- Paste the Pragmatist system prompt (from `06_the_pragmatist.md`)
- Paste the Match Brief
- Say: "Analyze the managerial psychology. Model the losing scenario — what does each manager do at 0-1 in the 60th minute? Assign a Pressure Edge Score."
- **Copy the full output.** Save it.

#### Step 7: Run Agent 6 — The Bookmaker
- Open a new chat
- Paste the Bookmaker system prompt (from `07_the_bookmaker.md`)
- Paste the Match Brief WITH the odds
- Say: "Why is this line here, and who does it benefit? Assign a Trap Rating."
- **Copy the full output.** Save it.

#### Step 8: Run Agent 7 — The Oracle (Preliminary Verdict)
- Open a new chat
- Paste the Oracle system prompt (from `05_the_oracle.md`)
- **First, paste the Memory Log** (from `memory_log.md`)
- Then paste ALL SIX specialist/bookmaker agent reports
- Say: "Run gate checks, synthesize reports, and deliver a preliminary verdict."
- **Copy the preliminary verdict.** Save it.

#### Step 9: Run Agent 8 — The Devil's Advocate
- Open a new chat
- Paste the Devil's Advocate system prompt (from `08_the_devils_advocate.md`)
- Paste ALL SIX specialist/bookmaker agent reports
- Paste the Oracle's PRELIMINARY verdict
- Say: "Build the kill case against every recommended bet. Tag all objections as DATA or NARRATIVE."
- **Copy the kill case.** Save it.

#### Step 10: Return to The Oracle — Final Verdict
- Go BACK to the Oracle chat (from Step 8)
- Paste the Devil's Advocate's kill case
- Say: "Apply the rebuttal rubric. Rebut or sustain each objection. Deliver the FINAL verdict."
- **This is your betting card.**

---

### AFTER THE MATCH

#### Step 11: Update the Memory Log
After results come in, add new entries to `memory_log.md`:

```
DATE | MATCH | MARKET | PICK | CONFIDENCE | RESULT | LESSON
2026-05-10 | Barcelona vs Real Madrid | Barça Win | Barça Win | 8/10 | ✅ WIN | [One-line lesson]
DA PERFORMANCE: [Did DA kill any bets that would have won? Did DA save you from any losses?]
```

#### Step 12: Update Pattern Analysis
Every 10-15 predictions, recalculate:
- Accuracy by market type (stratified by competition tier + match context)
- Accuracy by competition
- Confidence calibration (does 8/10 actually hit ~80%?)
- New blind spots
- Oracle rebuttal rate vs DA (flag if >80%)
- DA kill accuracy (ratio of losers killed to winners killed — target 3:1 to 4:1)

---

## FILE LOCATIONS

All prompts and the memory log are stored at:

```
Gamble/
├── 00_workflow_guide.md          ← This file (you're reading it)
├── 01_the_statistician.md        ← Agent 1 — Data & edge-finding (18%)
├── 02_the_tactician.md           ← Agent 2 — Tactical mismatches (18%)
├── 03_the_insider.md             ← Agent 3 — Context & risk scoring (20%)
├── 04_the_sharp.md               ← Agent 4 — Value, lines & liquidity (20%)
├── 05_the_oracle.md              ← Agent 7 — Coordinator + gate checks
├── 06_the_pragmatist.md          ← Agent 5 — Psychology & dark arts (12%)
├── 07_the_bookmaker.md           ← Agent 6 — Trap identification (12%)
├── 08_the_devils_advocate.md     ← Agent 8 — Bet killer (GATE ONLY)
├── memory_log.md                 ← Prediction history + pattern analysis
├── people_and_context.md         ← Personal reference (not part of system)
└── project_system_context.md     ← Full system architecture doc
```

---

## QUICK REFERENCE — AGENT WEIGHTS & OUTPUTS

| Agent | Weight | Structured Output | Gate Trigger |
|---|---|---|---|
| Statistician | 18% | Probability (%) + Edge Status | N/A |
| Tactician | 18% | Tactical Mismatch Score (1-10) | N/A |
| Insider | 20% | Context Risk Score (1-10) | Score ≥ 8 → NO BET |
| Sharp | 20% | Edge (%) + Sharp/Square | Edge < 5% → NO BET |
| Pragmatist | 12% | Pressure Edge Score (1-10) | Override power in knockouts/finals |
| Bookmaker | 12% | Trap Rating (1-10) | Rating ≥ 8 → NO BET; 5-7 + Edge ≤ 10% → NO BET |
| Devil's Advocate | GATE | Kill Case (DATA/NARRATIVE) | Unrebutted objections → NO BET |
| Oracle | Coordinator | Final Verdict | Enforces all gates + memory restrictions |

---

## ORACLE GATE CHECK SUMMARY

| Gate | Trigger | Result |
|---|---|---|
| Context Veto | Insider CRS ≥ 8 | NO BET |
| Value Veto | Sharp Edge < 5% | NO BET |
| Trap Veto | Bookmaker TR ≥ 8 | NO BET |
| Trap Kill | Bookmaker TR 5-7 AND Edge ≤ 10% | NO BET |
| Trap Friction | Bookmaker TR 5-7 AND Edge > 10% | Proceed with documented justification |
| Memory Restriction | <40% hit rate on 30+ stratified instances | Need 3-agent supermajority |
| Consensus Scrutiny | 4/5+ agents agree | Must document contrarian case |
| DA Gate | Unrebutted DATA or undefended NARRATIVE | Bet dies |
| Parlay Buffer | -20% buffer per leg | If any leg dies after buffer → no parlay |

---

## TIPS FOR BEST RESULTS

1. **Run agents in order: Statistician → Sharp → Insider → Tactician → Pragmatist → Bookmaker → Oracle → Devil's Advocate → Oracle Final.** The Sharp benefits from seeing the Statistician's probabilities. The DA writes last because it attacks everything above.
2. **Always update memory after matches.** The system gets smarter over time — but only if you're honest about results.
3. **Don't override the Oracle.** If you disagree, note it in the memory log and track whether your instinct or the system was right more often.
4. **The AVOID list is as valuable as the bet list.** Money saved is money earned.
5. **Lineups change everything.** If possible, wait for confirmed lineups before running the Insider and Oracle.
6. **Walking away is winning.** A session with zero bets because nothing survived the gates is a GOOD session. Output pressure is the enemy.
7. **Track the DA's kill accuracy.** If it's killing winners and losers at the same rate (1:1), it's too aggressive. If it almost never kills, it's a rubber stamp. Target: 3:1 to 4:1 (losers killed to winners killed).
8. **Monitor the Oracle's rebuttal rate.** If the Oracle is rebutting >80% of DA objections across 20+ matches, the DA needs strengthening.

---

## CONFIDENCE ADJUSTMENT (From Memory Log Analysis)

Based on historical performance, apply these adjustments:
- **Subtract 1.5 points** from initial confidence on ALL picks (systematic overconfidence — calibration data shows 7/10 picks hit ~50%, not 70%)
- **Subtract 2 points** on Over/Goals markets in dead rubbers
- **Subtract 1 point** on BTTS when the thesis relies on "desperate team must attack"
- **Add 1 point** on Double Chance picks (historically underrated — 83.3% hit rate)
- **Add 0.5 points** on Premier League predictions (best-performing league at 87.5%)
- **Subtract 1.5 points** on Champions League knockout predictions (worst-performing at 29%)
