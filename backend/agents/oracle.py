"""The Oracle — Coordinator, gate enforcer, and final decision-maker."""

import re

from agents.base_agent import BaseAgent


class Oracle(BaseAgent):
    """The final decision-maker who receives all specialist reports,
    enforces binary gates, resolves conflicts using priority rules,
    and delivers the final verdict. Not a specialist — a generalist
    who sees the whole picture.

    Structured outputs:
        - Verdict: EDGE_FOUND / NO_EDGE
        - Confidence: 0-10 (calibrated against historical performance)
        - Recommended markets
        - Gate check results
        - DA rebuttal log
    """

    def __init__(self):
        super().__init__(
            name="The Oracle",
            prompt_file="05_the_oracle.md",
            weight=1.0,  # Coordinator — not part of weighted average
            temperature=0.2,  # Slightly lower for more deterministic decisions
        )

    def run_preliminary(self, match_brief: str, agent_reports: str, memory_context: str = "") -> dict:
        """Run the Oracle's preliminary verdict (before DA review).

        Args:
            match_brief: The formatted match brief.
            agent_reports: Concatenated reports from all 6 specialist agents.
            memory_context: Memory log context with flags and restrictions.
        """
        context_parts = []
        if memory_context:
            context_parts.append(f"MEMORY LOG:\n{memory_context}")
        context_parts.append(f"SPECIALIST AGENT REPORTS:\n{agent_reports}")

        return self.run(match_brief, "\n\n".join(context_parts))

    def run_final(self, match_brief: str, preliminary_verdict: str, da_kill_case: str) -> dict:
        """Run the Oracle's final verdict after DA review.

        Args:
            match_brief: The formatted match brief.
            preliminary_verdict: The Oracle's own preliminary output.
            da_kill_case: The Devil's Advocate kill case to rebut.
        """
        context = (
            f"YOUR PRELIMINARY VERDICT:\n{preliminary_verdict}\n\n"
            f"DEVIL'S ADVOCATE KILL CASE:\n{da_kill_case}\n\n"
            "Apply the rebuttal rubric. Rebut or sustain each objection. "
            "Deliver the FINAL verdict."
        )
        return self.run(match_brief, context)

    def parse_output(self, raw_output: str) -> dict:
        base = super().parse_output(raw_output)

        # Extract confidence score
        confidence = self._extract_score(
            raw_output,
            r"Confidence[:\s]*(\d+(?:\.\d+)?)\s*/?\s*10",
        )
        base["structured_score"] = confidence

        # Determine verdict
        if re.search(r"NO\s*(?:BET|EDGE)", raw_output, re.IGNORECASE):
            base["edge_status"] = "NO_EDGE"
        elif re.search(
            r"(?:EDGE[_ ]FOUND|FINAL PREDICTION CARD|RECOMMENDED|BET)",
            raw_output,
            re.IGNORECASE,
        ):
            base["edge_status"] = "EDGE_FOUND"
        else:
            base["edge_status"] = "NO_EDGE"

        # Extract recommended markets/picks
        base["affected_markets"] = self._extract_markets(raw_output)

        # Extract rebuttal stats if present (final verdict)
        rebuttal_match = re.search(
            r"(\d+)\s*objections?\s*sustained.*?(\d+)\s*overruled",
            raw_output,
            re.IGNORECASE,
        )
        if rebuttal_match:
            sustained = int(rebuttal_match.group(1))
            overruled = int(rebuttal_match.group(2))
            total = sustained + overruled
            if total > 0:
                base["classification"] = (
                    f"Rebuttal Rate: {overruled}/{total} "
                    f"({overruled/total*100:.0f}%)"
                )

        return base
