"""The Pragmatist — Managerial psychology, dark arts, and pressure dynamics."""

from agents.base_agent import BaseAgent


class Pragmatist(BaseAgent):
    """Specialist in managerial psychology, tactical adaptability under
    pressure, and the 'dark arts' of football. Has override power in
    knockouts and finals. Weight: 12%.

    Structured outputs:
        - Pressure Edge Score (1-10)
        - Direction (which manager/team benefits)
        - Match Context Type
    """

    def __init__(self):
        super().__init__(
            name="The Pragmatist",
            prompt_file="06_the_pragmatist.md",
            weight=0.12,
        )

    def parse_output(self, raw_output: str) -> dict:
        base = super().parse_output(raw_output)

        # Extract Pressure Edge Score
        base["structured_score"] = self._extract_score(
            raw_output,
            r"PRESSURE EDGE SCORE[:\s]*(\d+(?:\.\d+)?)\s*/?\s*10",
        )

        # Extract direction
        direction = self._extract_tag(
            raw_output,
            r"Direction[:\s]*(?:Favors?\s+)?(.+?)(?:\n|$)",
        )
        if direction:
            base["direction"] = direction.strip()

        # Extract match context type
        context = self._extract_tag(
            raw_output,
            r"Match Context[:\s]*(.+?)(?:\n|$)",
        )
        if context:
            base["match_context"] = context.strip()

        base["affected_markets"] = self._extract_markets(raw_output)

        return base
