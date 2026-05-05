"""
planner.py — Planner Agent

Responsibility:
  - Parse the user's high-level goal
  - Produce a structured content strategy
  - Decide which channels to target and how many pieces to create

Extensibility:
  - Swap `_mock_plan` with a real LLM call to reason over strategy
"""

from __future__ import annotations
import re
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

@dataclass
class ContentPlan:
    goal: str
    strategy_summary: str
    channels: list[str]          # e.g. ["newsletter", "linkedin", "twitter"]
    topics_requested: int        # how many topics Research Agent should surface
    tone: str                    # e.g. "educational", "inspirational", "analytical"
    cadence: str                 # e.g. "weekly", "bi-weekly"
    target_audience_types: list[str]   # e.g. ["Founder", "Developer"]
    kpis: list[str]              # e.g. ["open_rate", "ctr"]


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

class PlannerAgent:
    """
    Converts a plain-English goal into a structured ContentPlan.

    Usage:
        plan = PlannerAgent().run("Grow my AI newsletter to 10k subscribers")
    """

    # Keyword → tone mapping (simple heuristic; replace with LLM classification)
    _TONE_RULES: list[tuple[list[str], str]] = [
        (["inspire", "motivat", "story", "journey"],       "inspirational"),
        (["analy", "research", "data", "report", "deep"],  "analytical"),
        (["teach", "learn", "how to", "guide", "tutorial"],"educational"),
        (["grow", "scale", "revenue", "monetiz", "business"],"strategic"),
    ]

    _DEFAULT_TONE = "educational"

    def run(self, goal: str) -> ContentPlan:
        """Main entry-point for the Planner Agent."""
        goal_lower = goal.lower()
        tone      = self._detect_tone(goal_lower)
        channels  = self._detect_channels(goal_lower)
        audiences = self._detect_audience(goal_lower)
        cadence   = self._detect_cadence(goal_lower)

        strategy_summary = (
            f"Execute a {cadence} {tone} content campaign across "
            f"{', '.join(channels)} targeting "
            f"{', '.join(audiences) if audiences else 'a broad audience'}. "
            f"Focus on high-engagement topics discovered via trend analysis, "
            f"then tailor messaging per audience segment."
        )

        return ContentPlan(
            goal=goal,
            strategy_summary=strategy_summary,
            channels=channels,
            topics_requested=3,
            tone=tone,
            cadence=cadence,
            target_audience_types=audiences,
            kpis=["open_rate", "ctr", "likes", "shares"],
        )

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _detect_tone(self, text: str) -> str:
        for keywords, tone in self._TONE_RULES:
            if any(kw in text for kw in keywords):
                return tone
        return self._DEFAULT_TONE

    def _detect_channels(self, text: str) -> list[str]:
        channels: list[str] = []
        if any(w in text for w in ["newsletter", "email", "subscribe", "inbox"]):
            channels.append("newsletter")
        if any(w in text for w in ["linkedin", "professional", "network"]):
            channels.append("linkedin")
        if any(w in text for w in ["twitter", "tweet", "thread", "x.com"]):
            channels.append("twitter")
        # Default: all three channels if none detected
        return channels or ["newsletter", "linkedin", "twitter"]

    def _detect_audience(self, text: str) -> list[str]:
        mapping = {
            "founder":   "Founder",
            "startup":   "Founder",
            "developer": "Developer",
            "engineer":  "Developer",
            "student":   "Student",
            "marketer":  "Marketer",
            "investor":  "Investor",
        }
        found = []
        for kw, label in mapping.items():
            if kw in text and label not in found:
                found.append(label)
        return found  # empty = all audience types

    def _detect_cadence(self, text: str) -> str:
        if "daily" in text:
            return "daily"
        if "bi-weekly" in text or "biweekly" in text:
            return "bi-weekly"
        if "monthly" in text:
            return "monthly"
        return "weekly"
