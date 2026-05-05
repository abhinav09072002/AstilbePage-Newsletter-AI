"""
writer.py — Writer Agent

Responsibility:
  - Generate newsletter, LinkedIn post, and Twitter thread for a given topic
  - Each piece follows: Hook → Body → CTA structure
  - Uses a mock LLM by default; swap for real LLM via WRITER_BACKEND env var

Extensibility:
  - Set env var USE_REAL_LLM=1 and provide ANTHROPIC_API_KEY to use Claude
  - Or call WriterAgent(backend="openai") to swap backends
"""

from __future__ import annotations
import os
import textwrap
from dataclasses import dataclass

from data.mock_data import CONTENT_TEMPLATES

# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

@dataclass
class ContentPiece:
    channel: str          # "newsletter" | "linkedin" | "twitter"
    topic: str
    audience_type: str
    tone: str
    hook: str
    body: str
    cta: str

    @property
    def full_text(self) -> str:
        if self.channel == "twitter":
            return f"{self.hook}\n\n{self.body}\n\n{self.cta}"
        return f"{self.hook}\n\n{self.body}\n\n---\n{self.cta}"

    def __str__(self) -> str:
        divider = "─" * 60
        return (
            f"[{self.channel.upper()}] Topic: {self.topic}\n"
            f"Audience: {self.audience_type} | Tone: {self.tone}\n"
            f"{divider}\n"
            f"🪝 HOOK\n{self.hook}\n\n"
            f"📄 BODY\n{self.body}\n\n"
            f"📣 CTA\n{self.cta}\n"
            f"{divider}"
        )


@dataclass
class WrittenContent:
    topic: str
    newsletter: ContentPiece
    linkedin: ContentPiece
    twitter: ContentPiece


# ---------------------------------------------------------------------------
# Mock LLM (zero-dependency, deterministic templates)
# ---------------------------------------------------------------------------

class MockLLM:
    """
    Template-based content generator.
    Produces realistic, structured content without any API calls.

    🔌 EXTENSION POINT: Replace this class with AnthropicLLM or OpenAILLM
    """

    HOOKS = {
        "newsletter": [
            "The {topic} wave is here — and most people are watching from the shore.",
            "What if the biggest {topic} opportunity is hiding in plain sight?",
            "I spent a week studying {topic}. Here's what nobody's talking about.",
        ],
        "linkedin": [
            "Hot take: {topic} is the most underrated skill in 2024.",
            "3 months ago I knew nothing about {topic}. Here's what changed.",
            "Everyone's talking about {topic}. But they're asking the wrong questions.",
        ],
        "twitter": [
            "🧵 Thread: Everything you need to know about {topic} in 5 minutes.",
            "Unpopular opinion about {topic}:",
            "{topic} is changing faster than anyone predicted. A thread →",
        ],
    }

    BODIES = {
        "newsletter": textwrap.dedent("""\
            The landscape around {topic} has shifted dramatically. Here's what the data shows:

            📊 Engagement with {topic} content is up 40% YoY — audiences are hungry.

            The key insight: {audience_type}s who embrace {topic} early are seeing 3× the
            growth of those who wait. The window is open, but not for long.

            Three things driving this trend:
            1. Accessibility — tools and knowledge are cheaper than ever
            2. Timing — the market is at an inflection point
            3. Community — a new generation of practitioners is forming

            Here's the {tone} angle worth understanding:
            The players winning with {topic} aren't the ones with the most resources —
            they're the ones with the clearest system. That's the edge you can build today.\
        """),

        "linkedin": textwrap.dedent("""\
            I've been tracking {topic} for 6 months. The pattern is clear.

            {audience_type}s who get ahead of this curve share one thing:
            they don't wait for permission. They build while others debate.

            The {tone} truth? {topic} rewards action over analysis.

            Here's what a practical first step looks like:
            → Pick one sub-area of {topic} to go deep on
            → Spend 30 minutes daily for 30 days
            → Share what you learn publicly

            The compounding effect is real.\
        """),

        "twitter": textwrap.dedent("""\
            1/ Most {audience_type}s underestimate {topic}. Here's the real picture.

            2/ The surface-level narrative: {topic} is complex, slow to adopt, risky.
               The actual data: CTR is up. Engagement is up. Early movers are thriving.

            3/ The {tone} framework that works:
               - Understand the core mechanism
               - Identify your unique angle
               - Build in public

            4/ The biggest mistake? Waiting until the playbook is written.
               By then, the edge is gone.

            5/ Start small. Stay consistent. Document everything.
               The {topic} opportunity belongs to those who show up.\
        """),
    }

    CTAS = {
        "newsletter": [
            "🔔 Subscribe for weekly breakdowns like this — drop your email below.",
            "Found this valuable? Forward it to one {audience_type} who needs to see it.",
            "Hit reply and tell me: what's your biggest question about {topic}?",
        ],
        "linkedin": [
            "💬 What's your take on {topic}? Drop it in the comments.",
            "♻️ Repost if this gave you a new perspective.",
            "🔗 Follow for more content on {topic} and what it means for {audience_type}s.",
        ],
        "twitter": [
            "RT this thread if it sparked an idea 🔁\nFollow @you for more {topic} threads.",
            "What did I miss? Reply below 👇",
            "Save this thread. You'll want it when {topic} hits mainstream. 🔖",
        ],
    }

    def generate(
        self,
        channel: str,
        topic: str,
        audience_type: str,
        tone: str,
        messaging_angle: str,
    ) -> tuple[str, str, str]:
        """Returns (hook, body, cta) strings."""
        fmt = dict(topic=topic, audience_type=audience_type, tone=tone)

        hooks = self.HOOKS[channel]
        ctas  = self.CTAS[channel]
        # Deterministic selection based on topic hash
        idx = hash(topic) % len(hooks)

        hook = hooks[idx].format(**fmt)
        body = self.BODIES[channel].format(**fmt)
        cta  = ctas[idx % len(ctas)].format(**fmt)
        return hook, body, cta


# ---------------------------------------------------------------------------
# Real LLM backend (activated via USE_REAL_LLM=1 env var)
# ---------------------------------------------------------------------------

class AnthropicLLM:
    """
    🔌 EXTENSION POINT — replace MockLLM with this class for real content.

    Requires:
      pip install anthropic
      export ANTHROPIC_API_KEY=sk-ant-...
      export USE_REAL_LLM=1
    """

    def generate(
        self,
        channel: str,
        topic: str,
        audience_type: str,
        tone: str,
        messaging_angle: str,
    ) -> tuple[str, str, str]:
        try:
            import anthropic  # type: ignore
        except ImportError:
            raise RuntimeError("pip install anthropic first")

        client = anthropic.Anthropic()
        template = CONTENT_TEMPLATES[channel]

        prompt = (
            f"You are an expert content writer.\n"
            f"Write a {channel} post about '{topic}' for a {audience_type} audience.\n"
            f"Tone: {tone}. Messaging angle: {messaging_angle}.\n"
            f"Word count: ~{template['word_count']} words.\n"
            f"Return ONLY valid JSON with keys: hook, body, cta.\n"
            f"No markdown, no preamble — raw JSON only."
        )

        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        import json
        data = json.loads(response.content[0].text)
        return data["hook"], data["body"], data["cta"]


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

class WriterAgent:
    """
    Generates newsletter + LinkedIn + Twitter content for a topic.

    Usage:
        content = WriterAgent().run(
            topic="AI startups",
            audience_type="Founder",
            tone="strategic",
            messaging_angle="Show how AI creates unfair advantages",
        )
    """

    def __init__(self, backend: str = "auto") -> None:
        use_real = os.getenv("USE_REAL_LLM", "0") == "1"
        if backend == "real" or use_real:
            self._llm = AnthropicLLM()
        else:
            self._llm = MockLLM()

    def run(
        self,
        topic: str,
        audience_type: str,
        tone: str,
        messaging_angle: str,
        channels: list[str] | None = None,
    ) -> WrittenContent:
        channels = channels or ["newsletter", "linkedin", "twitter"]

        pieces: dict[str, ContentPiece] = {}
        for channel in channels:
            hook, body, cta = self._llm.generate(
                channel=channel,
                topic=topic,
                audience_type=audience_type,
                tone=tone,
                messaging_angle=messaging_angle,
            )
            pieces[channel] = ContentPiece(
                channel=channel,
                topic=topic,
                audience_type=audience_type,
                tone=tone,
                hook=hook,
                body=body,
                cta=cta,
            )

        # Ensure all three channels always exist (fill missing with first available)
        fallback = pieces[list(pieces.keys())[0]]
        return WrittenContent(
            topic=topic,
            newsletter=pieces.get("newsletter", fallback),
            linkedin=pieces.get("linkedin", fallback),
            twitter=pieces.get("twitter", fallback),
        )
