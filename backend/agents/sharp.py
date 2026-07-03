"""The Sharp — Odds, value, line movement, and market classification."""

from agents.base_agent import BaseAgent


class Sharp(BaseAgent):
    """Professional betting market analyst who identifies where the
    market is wrong. Classifies markets as sharp-side or square-side.
    Weight: 20%.

    Structured outputs:
        - Edge (%) — Edge < 5% triggers NO BET gate
        - Classification: SHARP / SQUARE / NEUTRAL
    """

    def __init__(self):
        super().__init__(
            name="The Sharp",
            prompt_file="04_the_sharp.md",
            weight=0.20,
        )

    def parse_output(self, raw_output: str) -> dict:
        base = super().parse_output(raw_output)

        # Extract primary edge percentage (look for "Edge: +XX%" patterns)
        base["structured_score"] = self._extract_score(
            raw_output,
            r"Edge[:\s]*[+]?(\d+(?:\.\d+)?)\s*%",
        )

        # Extract sharp/square classification
        classification = self._extract_tag(
            raw_output,
            r"(?:Sharp/Square|Classification)[:\s]*\[?(SHARP|SQUARE|NEUTRAL)\]?",
        )
        if classification:
            base["classification"] = classification.upper()

        # Check for reverse line movement signal
        import re
        rlm = re.search(
            r"Reverse Line Movement[:\s]*(YES|NO)",
            raw_output,
            re.IGNORECASE,
        )
        if rlm and rlm.group(1).upper() == "YES":
            base["edge_status"] = "REVERSE_LINE_MOVEMENT"

        base["affected_markets"] = self._extract_markets(raw_output)

        return base
