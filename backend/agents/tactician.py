"""The Tactician — Formation clash, tactical mismatches, and exploit angles."""

from agents.base_agent import BaseAgent


class Tactician(BaseAgent):
    """Football coaching analyst who identifies exploitable tactical
    mismatches invisible to statistical models. Weight: 18%.

    Structured outputs:
        - Tactical Mismatch Score (1-10)
        - Direction (which team benefits)
        - Affected Markets
    """

    def __init__(self):
        super().__init__(
            name="The Tactician",
            prompt_file="02_the_tactician.md",
            weight=0.18,
        )

    def parse_output(self, raw_output: str) -> dict:
        base = super().parse_output(raw_output)

        # Extract Tactical Mismatch Score
        base["structured_score"] = self._extract_score(
            raw_output,
            r"TACTICAL MISMATCH SCORE[:\s]*(\d+(?:\.\d+)?)\s*/?\s*10",
        )

        # Extract direction
        direction = self._extract_tag(
            raw_output,
            r"Direction[:\s]*(?:Favors?\s+)?(.+?)(?:\n|$)",
        )
        if direction:
            base["direction"] = direction.strip()

        # Extract affected markets
        base["affected_markets"] = self._extract_markets(raw_output)

        return base
