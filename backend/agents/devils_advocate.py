"""The Devil's Advocate — The bet killer. GATE agent, zero weight."""

import re

from agents.base_agent import BaseAgent


class DevilsAdvocate(BaseAgent):
    """The last gate before real money is risked. Constructs the strongest
    possible case AGAINST every recommended bet. Zero weight — exists as
    a gate, not a voter.

    Structured outputs:
        - Objections with DATA/NARRATIVE tags
        - Kill strength: STRONG / MODERATE / WEAK
        - DATA objection count (irrebuttable)
        - NARRATIVE objection count (rebuttable with evidence)
    """

    def __init__(self):
        super().__init__(
            name="The Devil's Advocate",
            prompt_file="08_the_devils_advocate.md",
            weight=0.0,  # GATE agent — zero weight in consensus
        )

    def run_kill_case(
        self,
        match_brief: str,
        agent_reports: str,
        oracle_preliminary: str,
    ) -> dict:
        """Build the kill case against the Oracle's preliminary verdict.

        Args:
            match_brief: The formatted match brief.
            agent_reports: Concatenated reports from all 6 specialist agents.
            oracle_preliminary: The Oracle's preliminary verdict to attack.
        """
        context = (
            f"ALL SPECIALIST AGENT REPORTS:\n{agent_reports}\n\n"
            f"ORACLE'S PRELIMINARY VERDICT:\n{oracle_preliminary}\n\n"
            "Build the kill case against every recommended bet. "
            "Tag all objections as [DATA] or [NARRATIVE]."
        )
        return self.run(match_brief, context)

    def parse_output(self, raw_output: str) -> dict:
        base = super().parse_output(raw_output)

        # Count DATA vs NARRATIVE objections
        data_count = len(re.findall(r"\[DATA\]", raw_output, re.IGNORECASE))
        narrative_count = len(
            re.findall(r"\[NARRATIVE\]", raw_output, re.IGNORECASE)
        )

        base["structured_score"] = float(data_count + narrative_count)

        # Encode counts in classification
        base["classification"] = (
            f"DATA: {data_count} | NARRATIVE: {narrative_count}"
        )

        # Extract kill strength
        kill_strength = self._extract_tag(
            raw_output,
            r"(?:Overall )?[Kk]ill [Ss]trength[:\s]*(STRONG|MODERATE|WEAK)",
        )
        if kill_strength:
            base["edge_status"] = kill_strength.upper()

        # If any DATA objections exist, this is automatically a strong gate
        if data_count > 0:
            base["edge_status"] = base.get("edge_status") or "STRONG"

        return base
