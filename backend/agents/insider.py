"""The Insider — Context, motivation, injuries, and information asymmetry."""

from agents.base_agent import BaseAgent


class Insider(BaseAgent):
    """Football context specialist identifying what the public isn't
    pricing in: injuries, rotation, motivation, conditions. Weight: 20%.

    Structured outputs:
        - Context Risk Score (1-10) — Score >= 8 triggers NO BET gate
        - Per-market Context Risk Scores (if different)
    """

    def __init__(self):
        super().__init__(
            name="The Insider",
            prompt_file="03_the_insider.md",
            weight=0.20,
        )

    def parse_output(self, raw_output: str) -> dict:
        base = super().parse_output(raw_output)

        # Extract overall Context Risk Score
        base["structured_score"] = self._extract_score(
            raw_output,
            r"CONTEXT RISK SCORE[:\s]*(\d+(?:\.\d+)?)\s*/?\s*10",
        )

        # Extract per-market scores if present
        per_market = {}
        import re
        market_scores = re.findall(
            r"•\s*(Match Winner|Over/Under|BTTS|Clean Sheet|First Half)[:\s]*(\d+)/10",
            raw_output,
            re.IGNORECASE,
        )
        for market, score in market_scores:
            per_market[market.strip()] = float(score)

        if per_market:
            base["affected_markets"] = list(per_market.keys())
            # Store per-market scores in the direction field as a string repr
            base["direction"] = str(per_market)
        else:
            base["affected_markets"] = self._extract_markets(raw_output)

        return base
