"""
feedback.py — Feedback Agent

Responsibility:
  - Ingest performance data (mock or real)
  - Adjust topic-level weights for future content runs
  - Produce a feedback report with actionable insights

Extensibility:
  - Replace `_load_performance()` with Mailchimp / Beehiiv / Buffer API calls
  - Persist `_weights` to a DB between runs for true online learning
"""

from __future__ import annotations
from dataclasses import dataclass, field

from data.mock_data import PERFORMANCE


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

@dataclass
class TopicFeedback:
    topic: str
    ctr: float
    likes: int
    shares: int
    open_rate: float
    engagement_tier: str      # "high" | "medium" | "low"
    recommendation: str


@dataclass
class FeedbackReport:
    insights: list[TopicFeedback]
    top_performer: str
    avoid_topics: list[str]
    double_down_topics: list[str]
    adjusted_weights: dict[str, float]   # topic → multiplier for next run


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

class FeedbackAgent:
    """
    Analyses historical performance and returns actionable guidance.

    Usage:
        report = FeedbackAgent().run(topics=["AI startups", "Web3"])
    """

    # Thresholds for tier classification
    _HIGH_CTR       = 0.10
    _HIGH_LIKES     = 150
    _HIGH_OPEN_RATE = 0.35

    def __init__(self) -> None:
        # Mutable weight store — in production, persist to DB/cache
        self._weights: dict[str, float] = {}

    def run(self, topics: list[str]) -> FeedbackReport:
        """
        Args:
            topics: List of topic strings to analyse.
        """
        feedback_list = [self._analyse(t) for t in topics]
        feedback_list.sort(
            key=lambda f: (f.ctr + f.open_rate + f.likes / 300),
            reverse=True,
        )

        top = feedback_list[0].topic if feedback_list else "N/A"
        avoid  = [f.topic for f in feedback_list if f.engagement_tier == "low"]
        double = [f.topic for f in feedback_list if f.engagement_tier == "high"]

        weights = self._compute_weights(feedback_list)
        self._weights.update(weights)   # persist for next run

        return FeedbackReport(
            insights=feedback_list,
            top_performer=top,
            avoid_topics=avoid,
            double_down_topics=double,
            adjusted_weights=weights,
        )

    def get_weight(self, topic: str, default: float = 1.0) -> float:
        """Return the current engagement multiplier for a topic."""
        return self._weights.get(topic, default)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_performance(self, topic: str) -> dict:
        """
        🔌 EXTENSION POINT
        Replace with: return analytics_client.get_stats(topic)
        """
        return PERFORMANCE.get(topic, {"ctr": 0.05, "likes": 40, "shares": 8, "open_rate": 0.20})

    def _analyse(self, topic: str) -> TopicFeedback:
        perf = self._load_performance(topic)
        ctr        = perf.get("ctr", 0.05)
        likes      = perf.get("likes", 40)
        open_rate  = perf.get("open_rate", 0.20)
        shares     = perf.get("shares", 8)

        tier = self._classify(ctr, likes, open_rate)
        recommendation = self._recommend(tier, topic, ctr, likes)

        return TopicFeedback(
            topic=topic,
            ctr=ctr,
            likes=likes,
            shares=shares,
            open_rate=open_rate,
            engagement_tier=tier,
            recommendation=recommendation,
        )

    def _classify(self, ctr: float, likes: int, open_rate: float) -> str:
        score = (
            (1 if ctr >= self._HIGH_CTR else 0)
            + (1 if likes >= self._HIGH_LIKES else 0)
            + (1 if open_rate >= self._HIGH_OPEN_RATE else 0)
        )
        if score >= 2: return "high"
        if score == 1: return "medium"
        return "low"

    def _recommend(self, tier: str, topic: str, ctr: float, likes: int) -> str:
        if tier == "high":
            return (
                f"'{topic}' is a top performer (CTR {ctr:.0%}, {likes} likes). "
                "Create a series or sequel — audience appetite is proven."
            )
        if tier == "medium":
            return (
                f"'{topic}' shows moderate engagement. "
                "Test a sharper hook or different CTA to push into 'high' tier."
            )
        return (
            f"'{topic}' underperforms. Consider reframing the angle "
            "or deprioritising until market interest recovers."
        )

    def _compute_weights(self, feedbacks: list[TopicFeedback]) -> dict[str, float]:
        """Assign a multiplier per topic to influence future Research Agent scoring."""
        tier_multiplier = {"high": 1.3, "medium": 1.0, "low": 0.7}
        return {
            f.topic: tier_multiplier[f.engagement_tier]
            for f in feedbacks
        }
