"""The Bookmaker — Adversarial trap identification."""

from agents.base_agent import BaseAgent


class Bookmaker(BaseAgent):
    """Former oddsmaker who thinks like the person setting the line.
    Identifies traps, public bias exploitation, and manufactured pricing.
    Weight: 12%.

    Structured outputs:
        - Trap Rating (1-10) — Rating >= 8 triggers NO BET gate
        - Most suspicious markets
    """

    def __init__(self):
        super().__init__(
            name="The Bookmaker",
            prompt_file="07_the_bookmaker.md",
            weight=0.12,
        )

    def parse_output(self, raw_output: str) -> dict:
        base = super().parse_output(raw_output)

        # Extract Trap Rating
        base["structured_score"] = self._extract_score(
            raw_output,
            r"TRAP RATING[:\s]*(\d+(?:\.\d+)?)\s*/?\s*10",
        )

        # Extract most suspicious markets
        import re
        suspicious = re.findall(
            r"Most suspicious market\(?s?\)?[:\s]*(.+?)(?:\n|$)",
            raw_output,
            re.IGNORECASE,
        )
        if suspicious:
            # Parse comma-separated or bullet-pointed market names
            markets = []
            for s in suspicious:
                for m in re.split(r"[,•\|]", s):
                    cleaned = m.strip().strip("•").strip()
                    if cleaned and len(cleaned) < 50:
                        markets.append(cleaned)
            base["affected_markets"] = markets or self._extract_markets(raw_output)
        else:
            base["affected_markets"] = self._extract_markets(raw_output)

        # Extract who benefits
        benefits = self._extract_tag(
            raw_output,
            r"Who benefits[:\s]*(.+?)(?:\n|$)",
        )
        if benefits:
            base["direction"] = benefits.strip()

        return base
