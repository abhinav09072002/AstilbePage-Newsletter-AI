"""
audience.py — Audience Agent

Responsibility:
  - Match trending topics to the most relevant audience segments
  - Return enriched audience profiles with tailored messaging hints

Extensibility:
  - Replace `_load_audience()` with real CRM / email-list segment data
  - Add ML-based persona scoring to replace keyword matching
"""

from __future__ import annotations
from dataclasses import dataclass

from data.mock_data import AUDIENCE


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

@dataclass
class AudienceProfile:
    audience_type: str
    interest: str
    pain_point: str
    preferred_format: str
    relevance_score: float      # 0-1, how well this persona fits the topic
    messaging_angle: str        # tailored hook direction for the writer


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

class AudienceAgent:
    """
    Given a topic, return the ranked list of audience profiles best suited
    to receive content on that topic.

    Usage:
        profiles = AudienceAgent().run(topic="AI startups", top_n=2)
    """

    # topic-keyword → audience-type affinities
    _AFFINITIES: dict[str, list[str]] = {
        "ai":           ["Developer", "Founder", "Investor"],
        "startup":      ["Founder", "Investor", "Student"],
        "remote":       ["Developer", "Marketer", "Student"],
        "web3":         ["Developer", "Investor", "Founder"],
        "productivity": ["Student", "Developer", "Marketer"],
        "creator":      ["Marketer", "Student", "Founder"],
        "mental":       ["Student", "Developer", "Marketer"],
        "no-code":      ["Marketer", "Founder", "Student"],
        "growth":       ["Founder", "Marketer", "Investor"],
        "market":       ["Investor", "Founder", "Marketer"],
    }

    # Messaging angle templates per pain_point keyword
    _ANGLE_TEMPLATES = {
        "growth & fundraising":  "Show how {topic} creates unfair advantages for founders",
        "staying up-to-date":    "Break down what {topic} means for engineers right now",
        "career direction":      "Explain how {topic} opens doors for new entrants",
        "ROI on content":        "Prove how {topic} drives measurable content results",
        "deal flow signals":     "Reveal the hidden signals in {topic} for smart capital allocation",
    }

    def run(
        self,
        topic: str,
        filter_types: list[str] | None = None,
        top_n: int = 3,
    ) -> list[AudienceProfile]:
        """
        Args:
            topic:        Trending topic string.
            filter_types: If set, only consider these audience types.
            top_n:        Max number of audience profiles to return.
        """
        personas = self._load_audience()
        if filter_types:
            personas = [p for p in personas if p["type"] in filter_types]

        scored = [
            self._score_persona(p, topic)
            for p in personas
        ]
        scored.sort(key=lambda x: x.relevance_score, reverse=True)
        return scored[:top_n]

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_audience(self) -> list[dict]:
        """
        🔌 EXTENSION POINT
        Replace with: return crm_client.get_segments()
        """
        return AUDIENCE

    def _score_persona(self, persona: dict, topic: str) -> AudienceProfile:
        topic_lower = topic.lower()
        score = 0.0

        # Check keyword affinities
        for keyword, preferred_types in self._AFFINITIES.items():
            if keyword in topic_lower:
                if persona["type"] in preferred_types:
                    rank = preferred_types.index(persona["type"])
                    score += 1.0 - rank * 0.25   # 1.0, 0.75, 0.5 …

        # Interest match bonus
        if persona["interest"].lower() in topic_lower:
            score += 0.5

        relevance = min(round(score / 2.0, 2), 1.0)   # normalise to 0-1

        angle_template = self._ANGLE_TEMPLATES.get(
            persona["pain_point"],
            "Explore how {topic} impacts your work"
        )
        messaging_angle = angle_template.format(topic=topic)

        return AudienceProfile(
            audience_type=persona["type"],
            interest=persona["interest"],
            pain_point=persona["pain_point"],
            preferred_format=persona["preferred_format"],
            relevance_score=relevance,
            messaging_angle=messaging_angle,
        )
