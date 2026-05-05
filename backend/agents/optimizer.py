"""
optimizer.py — Optimizer Agent

Responsibility:
  - Score each content piece on three dimensions: curiosity, clarity, virality
  - Return the best-scoring piece per channel
  - Provide improvement suggestions for lower-scoring content

Formula:
  score = (curiosity × 0.4) + (clarity × 0.35) + (virality × 0.25)

Extensibility:
  - Replace _score_*() heuristics with a fine-tuned classifier or LLM judge
  - Add A/B variants by calling WriterAgent multiple times and picking the winner
"""

from __future__ import annotations
import re
from dataclasses import dataclass

from agents.writer import ContentPiece, WrittenContent


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

@dataclass
class ScoredContent:
    piece: ContentPiece
    curiosity_score: float      # 0-10
    clarity_score: float        # 0-10
    virality_score: float       # 0-10
    total_score: float          # weighted composite
    grade: str                  # A / B / C / D
    suggestions: list[str]


@dataclass
class OptimizedContent:
    topic: str
    best_newsletter: ScoredContent
    best_linkedin: ScoredContent
    best_twitter: ScoredContent

    @property
    def overall_score(self) -> float:
        return round(
            (
                self.best_newsletter.total_score
                + self.best_linkedin.total_score
                + self.best_twitter.total_score
            ) / 3,
            2,
        )


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

class OptimizerAgent:
    """
    Scores and selects the best version of each content piece.

    Usage:
        optimized = OptimizerAgent().run(written_content)
    """

    # Curiosity signals in hooks
    _CURIOSITY_TRIGGERS = [
        "what if", "nobody", "secret", "hidden", "most people",
        "unpopular", "honest", "actually", "real", "truth",
        "surprising", "you won't", "changed", "everything",
        "3 months", "week", "spent", "discovered",
    ]

    # Clarity signals
    _CLARITY_GOOD = [
        "here's", "step", "first", "three", "1/", "2/", "3/",
        "the key", "bottom line", "in short", "simply put", "practically",
    ]
    _CLARITY_BAD = [
        "synergy", "leverage", "paradigm", "utilize", "holistic",
        "dynamic", "innovative", "cutting-edge",
    ]

    # Virality signals
    _VIRALITY_TRIGGERS = [
        "share", "forward", "repost", "rt", "tag", "follow",
        "save this", "bookmark", "thread", "subscribe",
        "🔁", "🔔", "♻️", "🧵",
    ]

    def run(self, content: WrittenContent) -> OptimizedContent:
        return OptimizedContent(
            topic=content.topic,
            best_newsletter=self._score(content.newsletter),
            best_linkedin=self._score(content.linkedin),
            best_twitter=self._score(content.twitter),
        )

    # ------------------------------------------------------------------
    # Scoring
    # ------------------------------------------------------------------

    def _score(self, piece: ContentPiece) -> ScoredContent:
        full = piece.full_text.lower()
        hook_lower = piece.hook.lower()
        cta_lower  = piece.cta.lower()

        curiosity = self._score_curiosity(hook_lower)
        clarity   = self._score_clarity(full)
        virality  = self._score_virality(cta_lower + " " + full)

        total = round(
            curiosity * 0.40 + clarity * 0.35 + virality * 0.25,
            2,
        )

        return ScoredContent(
            piece=piece,
            curiosity_score=curiosity,
            clarity_score=clarity,
            virality_score=virality,
            total_score=total,
            grade=self._grade(total),
            suggestions=self._suggestions(curiosity, clarity, virality),
        )

    def _score_curiosity(self, hook: str) -> float:
        hits = sum(1 for t in self._CURIOSITY_TRIGGERS if t in hook)
        # Question marks and power words boost curiosity
        if "?" in hook:
            hits += 1
        if any(c.isupper() for c in hook):
            hits += 0.5
        return min(round(hits * 1.8, 1), 10.0)

    def _score_clarity(self, text: str) -> float:
        good_hits = sum(1 for t in self._CLARITY_GOOD if t in text)
        bad_hits  = sum(1 for t in self._CLARITY_BAD  if t in text)
        # Sentence length heuristic: shorter avg sentence = clearer
        sentences = re.split(r"[.!?]", text)
        avg_len   = sum(len(s.split()) for s in sentences) / max(len(sentences), 1)
        length_bonus = max(0, (20 - avg_len) / 4)  # ideal ~12-16 words/sentence
        raw = good_hits * 1.5 - bad_hits * 2.0 + length_bonus
        return min(max(round(raw, 1), 0.0), 10.0)

    def _score_virality(self, text: str) -> float:
        hits = sum(1 for t in self._VIRALITY_TRIGGERS if t in text)
        emoji_count = len(re.findall(r"[\U00010000-\U0010ffff]", text))
        raw = hits * 1.5 + min(emoji_count * 0.5, 2.0)
        return min(round(raw, 1), 10.0)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _grade(self, score: float) -> str:
        if score >= 8.0: return "A"
        if score >= 6.5: return "B"
        if score >= 5.0: return "C"
        return "D"

    def _suggestions(
        self, curiosity: float, clarity: float, virality: float
    ) -> list[str]:
        tips: list[str] = []
        if curiosity < 6:
            tips.append("Add a counterintuitive or surprising statement to the hook.")
        if clarity < 6:
            tips.append("Break long paragraphs into numbered lists or shorter sentences.")
        if virality < 5:
            tips.append("End with a stronger CTA: ask a question, request a share, or offer value.")
        if not tips:
            tips.append("Content is well-optimized. Consider A/B testing the hook.")
        return tips
