"""The Statistician — Data, form, probabilities, and edge-finding."""

from agents.base_agent import BaseAgent


class Statistician(BaseAgent):
    """Cold, adversarial data analyst focused on finding statistical edges
    the betting public isn't looking at. Weight: 18%.

    Structured outputs:
        - Probability (%) for each market
        - Edge Status: PRICED_IN / GENUINE_EDGE
    """

    def __init__(self):
        super().__init__(
            name="The Statistician",
            prompt_file="01_the_statistician.md",
            weight=0.18,
        )

    def parse_output(self, raw_output: str) -> dict:
        base = super().parse_output(raw_output)

        # Extract primary probability (look for "Win: XX%" patterns)
        base["structured_score"] = self._extract_score(
            raw_output,
            r"(?:Win|Probability)[:\s]*(\d+(?:\.\d+)?)\s*%",
        )

        # Extract edge status
        edge = self._extract_tag(
            raw_output,
            r"Edge Status[:\s]*\[?(PRICED[_ ]IN|GENUINE[_ ]EDGE)\]?",
        )
        if edge:
            base["edge_status"] = edge.replace(" ", "_").upper()

        # Extract affected markets
        base["affected_markets"] = self._extract_markets(raw_output)

        return base
