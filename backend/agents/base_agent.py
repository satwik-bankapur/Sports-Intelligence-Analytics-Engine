"""Base agent class with common LLM logic and prompt loading."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from config import get_settings

# Directory containing the original .md prompt files
PROMPTS_DIR = Path(__file__).resolve().parent.parent.parent / "docs" / "agent_prompts"

# Analytics framing prefix added to all agent prompts
ANALYTICS_PREFIX = (
    "You are part of a sports intelligence system that identifies market "
    "inefficiencies and analytical edges. Your role is analysis, not gambling "
    "advice. Provide your analysis in the structured format specified below.\n\n"
)


class BaseAgent:
    """Base class for all specialist agents.

    Handles LLM initialization, prompt loading from .md files, and
    provides a common `run()` interface. Each agent subclass overrides
    `parse_output()` to extract its specific structured data.
    """

    def __init__(
        self,
        name: str,
        prompt_file: str,
        weight: float,
        temperature: Optional[float] = None,
    ):
        self.name = name
        self.weight = weight
        self._prompt_file = prompt_file
        self._temperature = temperature
        self._llm = None  # Lazy initialization

        # Load the system prompt from the .md file
        self.system_prompt = self._load_prompt()

    @property
    def llm(self):
        """Lazy LLM initialization — only created on first use.

        This allows the server to start without an API key configured.
        """
        if self._llm is None:
            settings = get_settings()
            if not settings.gemini_api_key:
                raise RuntimeError(
                    "GEMINI_API_KEY is not set. Add it to your .env file."
                )
            self._llm = ChatGoogleGenerativeAI(
                model=settings.llm_model,
                google_api_key=settings.gemini_api_key,
                temperature=self._temperature or settings.llm_temperature,
            )
        return self._llm

    def _load_prompt(self) -> str:
        """Load the system prompt from the agent's markdown file.

        Strips the markdown title and '## SYSTEM PROMPT' header, keeping
        the actual prompt content. Prepends the analytics framing prefix.
        """
        prompt_path = PROMPTS_DIR / self._prompt_file
        if not prompt_path.exists():
            raise FileNotFoundError(
                f"Prompt file not found: {prompt_path}. "
                f"Ensure docs/agent_prompts/{self._prompt_file} exists."
            )

        raw = prompt_path.read_text(encoding="utf-8")

        # Remove the markdown title line (e.g., "# AGENT 1 — THE STATISTICIAN")
        # and the "## SYSTEM PROMPT" header — keep everything after
        lines = raw.split("\n")
        content_lines = []
        past_header = False
        for line in lines:
            if not past_header:
                # Skip until we've passed the "## SYSTEM PROMPT" line
                if line.strip().upper() == "## SYSTEM PROMPT":
                    past_header = True
                continue
            content_lines.append(line)

        prompt_body = "\n".join(content_lines).strip()
        return ANALYTICS_PREFIX + prompt_body

    def run(self, match_brief: str, context: str = "") -> dict:
        """Run the agent on a match brief and return structured output.

        Args:
            match_brief: The formatted match brief text.
            context: Optional context from upstream agents.

        Returns:
            AgentReport dict with raw output and parsed structured data.
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("human", "{input}"),
        ])

        chain = prompt | self.llm

        user_input = f"MATCH BRIEF:\n{match_brief}"
        if context:
            user_input += (
                f"\n\nADDITIONAL CONTEXT FROM OTHER AGENTS:\n{context}"
            )

        response = chain.invoke({"input": user_input})
        return self.parse_output(response.content)

    def parse_output(self, raw_output: str) -> dict:
        """Parse the LLM's raw output into structured data.

        Override in each agent subclass to extract agent-specific scores.

        Args:
            raw_output: The raw text response from the LLM.

        Returns:
            AgentReport dict.
        """
        return {
            "agent_name": self.name,
            "weight": self.weight,
            "raw_output": raw_output,
            "structured_score": None,
            "edge_status": None,
            "classification": None,
            "direction": None,
            "affected_markets": None,
            "match_context": None,
        }

    # ── Parsing Helpers ────────────────────────────────────────────────

    @staticmethod
    def _extract_score(text: str, pattern: str) -> Optional[float]:
        """Extract a numeric score using a regex pattern."""
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1))
            except (ValueError, IndexError):
                return None
        return None

    @staticmethod
    def _extract_tag(text: str, pattern: str) -> Optional[str]:
        """Extract a tagged value using a regex pattern."""
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return None

    @staticmethod
    def _extract_markets(text: str) -> list[str]:
        """Extract affected markets from common patterns."""
        markets = []
        market_keywords = [
            "Match Winner", "Over 2.5", "Over 3.5", "Under 2.5",
            "Under 3.5", "BTTS", "Both Teams to Score", "Clean Sheet",
            "Win to Nil", "Double Chance", "Asian Handicap",
            "First Half", "HT/FT", "Correct Score",
            "Over 1.5", "Under 1.5",
        ]
        for keyword in market_keywords:
            if keyword.lower() in text.lower():
                markets.append(keyword)
        return markets

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name!r}, weight={self.weight})"
