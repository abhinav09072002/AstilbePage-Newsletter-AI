"""
research.py — Research Agent

Responsibility:
  - Surface the top trending topics relevant to the plan
  - Enrich each topic with its historical performance signal

Extensibility:
  - Replace `_load_trends()` with a real API call:
      e.g. Google Trends, Twitter API, Exploding Topics, SparkToro
  - Replace `_enrich_with_performance()` with your analytics backend
"""

from __future__ import annotations
from dataclasses import dataclass, field

from data.mock_data import MOCK_TRENDS, PERFORMANCE


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

@dataclass
class TrendingTopic:
    topic: str
    engagement: int          # 0-100 trend score
    category: str
    ctr: float               # historical click-through rate (0-1)
    likes: int               # historical likes / reactions
    open_rate: float         # for newsletter content
    shares: int              # social shares
    composite_score: float = field(init=False)

    def __post_init__(self) -> None:
        # Composite: 50% trend engagement + 30% CTR×100 + 20% open_rate×100
        self.composite_score = round(
            0.50 * self.engagement
            + 0.30 * (self.ctr * 100)
            + 0.20 * (self.open_rate * 100),
            2,
        )


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

class ResearchAgent:
    """
    Returns the top N trending topics ranked by composite score.

    Usage:
        topics = ResearchAgent().run(top_n=3, category_filter="technology")
    """

    def run(
        self,
        top_n: int = 3,
        category_filter: str | None = None,
    ) -> list[TrendingTopic]:
        """
        Args:
            top_n:            How many topics to return.
            category_filter:  If set, restrict to a specific category
                              (e.g. "technology", "lifestyle").
        """
        raw_trends = self._load_trends()
        if category_filter:
            raw_trends = [t for t in raw_trends if t["category"] == category_filter]

        enriched = [self._enrich(t) for t in raw_trends]
        enriched.sort(key=lambda x: x.composite_score, reverse=True)
        return enriched[:top_n]

    # ------------------------------------------------------------------
    # Data sources — swap these methods to plug in real data
    # ------------------------------------------------------------------

    def _load_trends(self) -> list[dict]:
        """
        🔌 EXTENSION POINT
        Replace with:  return fetch_google_trends()  or  return twitter_api.trending()
        Current impl:  returns built-in MOCK_TRENDS list
        """
        return MOCK_TRENDS

    def _enrich(self, trend: dict) -> TrendingTopic:
        """Merge trend data with historical performance."""
        perf = self._load_performance(trend["topic"])
        return TrendingTopic(
            topic=trend["topic"],
            engagement=trend["engagement"],
            category=trend["category"],
            ctr=perf.get("ctr", 0.05),
            likes=perf.get("likes", 50),
            open_rate=perf.get("open_rate", 0.25),
            shares=perf.get("shares", 10),
        )

    def _load_performance(self, topic: str) -> dict:
        """
        🔌 EXTENSION POINT
        Replace with:  return analytics_client.get_stats(topic)
        Current impl:  looks up PERFORMANCE dict; returns defaults if missing
        """
        return PERFORMANCE.get(topic, {})
