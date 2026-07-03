"""Priority 0 — Prompt Validation on Gemini Flash.

Runs each agent against a real match brief to verify:
1. Structured output format works on Gemini
2. Key scores are extractable
3. No preamble/code-block issues
4. Response is within expected length

Runs agents one at a time to stay within 15 RPM rate limit.
"""

import sys
import os
import time
import traceback

# Force UTF-8 output on Windows
os.environ["PYTHONIOENCODING"] = "utf-8"
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

# Add backend to path
sys.path.insert(0, ".")

from agents.statistician import Statistician
from agents.tactician import Tactician
from agents.insider import Insider
from agents.sharp import Sharp
from agents.pragmatist import Pragmatist
from agents.bookmaker import Bookmaker

# Real match brief for testing
MATCH_BRIEF = """MATCH: Switzerland vs Canada
COMPETITION: FIFA World Cup 2026 - Group Stage
DATE: 2026-06-29, 21:00 CET
VENUE: MetLife Stadium, New Jersey, USA
CURRENT ODDS: Switzerland Win: 2.60 | Draw: 3.10 | Canada Win: 2.90 | O2.5: 2.10 | BTTS: 1.85
LINE MOVEMENT: Switzerland opened at 2.45, now at 2.60 (drifting out). Canada opened at 3.10, now at 2.90 (shortening). Over 2.5 stable.
KNOWN TEAM NEWS: Xhaka confirmed fit. Canada missing Alphonso Davies (hamstring). Jonathan David starts.
CONTEXT: Both teams need a result to stay alive in group. Switzerland drew opener 1-1 vs Cameroon. Canada lost opener 0-2 vs France. This is effectively a must-win for Canada.
LINEUPS: Not yet confirmed (T-3h)."""

AGENTS = [
    ("Statistician", Statistician, "structured_score (probability %)"),
    ("Tactician", Tactician, "structured_score (TMS 1-10)"),
    ("Insider", Insider, "structured_score (CRS 1-10)"),
    ("Pragmatist", Pragmatist, "structured_score (PES 1-10)"),
    ("Bookmaker", Bookmaker, "structured_score (TR 1-10)"),
]

# Sharp runs last -- it needs Statistician output
SHARP_AGENT = ("Sharp", Sharp, "structured_score (Edge %)")


def validate_agent(name, agent_class, expected_output, context=""):
    """Run one agent and check its output."""
    print(f"\n{'='*60}")
    print(f"  TESTING: {name}")
    print(f"{'='*60}")

    try:
        agent = agent_class()
        start = time.time()
        result = agent.run(MATCH_BRIEF, context)
        duration = round(time.time() - start, 1)

        raw = result.get("raw_output", "")
        score = result.get("structured_score")
        edge = result.get("edge_status")
        classification = result.get("classification")
        direction = result.get("direction")
        markets = result.get("affected_markets")

        # Output checks
        word_count = len(raw.split())
        has_preamble = raw.strip().startswith(("Sure", "Here", "Of course", "I'd", "Let me"))
        has_codeblock = "```" in raw
        first_50 = raw[:200].replace("\n", " ").strip()

        print(f"  Duration:       {duration}s")
        print(f"  Words:          {word_count}")
        print(f"  Score:          {score}")
        print(f"  Edge Status:    {edge}")
        print(f"  Classification: {classification}")
        print(f"  Direction:      {direction}")
        print(f"  Markets:        {markets}")
        print(f"  Has preamble:   {'YES [!]' if has_preamble else 'NO [ok]'}")
        print(f"  Has codeblock:  {'YES [!]' if has_codeblock else 'NO [ok]'}")
        print(f"  First 200 chars: {first_50}")
        print()

        # Verdict
        issues = []
        if score is None:
            issues.append(f"CRITICAL: {expected_output} not extracted!")
        if has_preamble:
            issues.append("WARNING: Gemini added preamble before output")
        if has_codeblock:
            issues.append("WARNING: Output wrapped in code blocks")
        if word_count > 2500:
            issues.append(f"WARNING: Response very long ({word_count} words)")
        if word_count < 100:
            issues.append(f"WARNING: Response very short ({word_count} words)")

        if issues:
            for issue in issues:
                print(f"  [!] {issue}")
        else:
            print(f"  [OK] ALL CHECKS PASSED")

        return result

    except Exception as e:
        print(f"  [FAIL] {e}")
        traceback.print_exc()
        return None


def main():
    print("=" * 60)
    print("  PRIORITY 0: GEMINI PROMPT VALIDATION")
    print(f"  Match: Switzerland vs Canada (WC 2026)")
    print(f"  Model: gemini-2.5-flash")
    print("=" * 60)

    results = {}
    statistician_output = ""

    # Run independent agents first
    for name, agent_class, expected in AGENTS:
        result = validate_agent(name, agent_class, expected)
        results[name] = result

        # Save Statistician output for Sharp
        if name == "Statistician" and result:
            statistician_output = result.get("raw_output", "")

        # Rate limit: wait 5 seconds between calls
        print("  ... Waiting 5s (rate limit)...")
        time.sleep(5)

    # Run Sharp with Statistician context
    print("\n  NOTE: Sharp receives Statistician's output as context")
    result = validate_agent(
        "Sharp", Sharp, "structured_score (Edge %)",
        context=statistician_output,
    )
    results["Sharp"] = result

    # Summary
    print("\n" + "=" * 60)
    print("  VALIDATION SUMMARY")
    print("=" * 60)

    for name, result in results.items():
        if result is None:
            print(f"  [FAIL] {name}: FAILED (exception)")
        elif result.get("structured_score") is None:
            print(f"  [!]   {name}: Score NOT extracted -- regex needs fixing")
        else:
            print(f"  [OK]  {name}: Score = {result['structured_score']}")

    print("\n  Done. Review output above for format issues.")


if __name__ == "__main__":
    main()
