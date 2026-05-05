"""
main.py — Newsletter AI Studio · FastAPI Backend
Real Claude-powered 6-agent pipeline with SSE streaming.

Run:
  uvicorn main:app --reload --port 8000
"""

from __future__ import annotations
import json
import os
import time
import asyncio
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

import anthropic

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Newsletter AI Studio",
    description="6-agent Claude-powered content pipeline with SSE streaming.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Anthropic client  (API key from env, or set directly here)
# ---------------------------------------------------------------------------

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
MODEL = "claude-sonnet-4-20250514"

def get_client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def call_claude(system: str, user: str, max_tokens: int = 1500) -> str:
    """Synchronous Claude call, returns raw text."""
    client = get_client()
    response = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    text = response.content[0].text.strip()
    # Strip markdown code fences if present
    import re
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    return match.group(1).strip() if match else text


def call_claude_json(system: str, user: str, max_tokens: int = 1500) -> dict:
    """Call Claude and parse JSON response."""
    raw = call_claude(system, user, max_tokens)
    return json.loads(raw)


# ---------------------------------------------------------------------------
# Real Agent implementations
# ---------------------------------------------------------------------------

def run_planner(goal: str, tone_override: str | None = None) -> dict:
    system = "You are a content strategy planner. Respond ONLY with valid JSON, no markdown fences."
    prompt = f"""Parse this goal and return a structured content plan.
Goal: "{goal}"

Return exactly this JSON:
{{
  "strategy_summary": "1-2 sentence strategy",
  "tone": "educational|inspirational|analytical|strategic",
  "cadence": "weekly|bi-weekly|monthly|daily",
  "target_audience": "who this content is for",
  "channels": ["newsletter","linkedin","twitter"],
  "kpis": ["open_rate","ctr","shares","likes"]
}}"""
    data = call_claude_json(system, prompt, 600)
    if tone_override:
        data["tone"] = tone_override.lower()
    return data


def run_research(goal: str) -> dict:
    system = "You are a content research agent. Respond ONLY with valid JSON, no markdown fences."
    prompt = f"""Research 3 trending, specific content angles for this goal: "{goal}"

Return exactly this JSON:
{{
  "topics": [
    {{
      "topic": "specific, compelling topic angle",
      "engagement": 0.85,
      "category": "Technology|Business|Productivity|Marketing|Health|Finance",
      "ctr": 0.042,
      "open_rate": 0.38,
      "composite_score": 0.82,
      "why_trending": "one sentence reason this is timely"
    }}
  ]
}}

Return 3 topics sorted by composite_score descending. Topics must be specific and actionable, not generic."""
    return call_claude_json(system, prompt, 700)


def run_audience(topic: str, plan: dict, audience_override: str | None = None) -> dict:
    system = "You are an audience segmentation agent. Respond ONLY with valid JSON, no markdown fences."
    prompt = f"""Identify the ideal audience segment for this content.
Topic: "{topic}"
Campaign tone: {plan.get('tone', 'educational')}

Return exactly this JSON:
{{
  "audience_type": "Developer|Founder|Marketer|Executive|Student|General|Professional",
  "messaging_angle": "one specific, compelling angle tailored to this audience",
  "preferred_format": "newsletter|thread|post|long-form",
  "pain_points": ["specific pain 1", "specific pain 2", "specific pain 3"],
  "motivations": ["motivation 1", "motivation 2", "motivation 3"]
}}"""
    data = call_claude_json(system, prompt, 500)
    if audience_override:
        data["audience_type"] = audience_override
    return data


def run_writer(topic: str, audience: dict, plan: dict, length: str = "standard") -> dict:
    word_targets = {"concise": 300, "standard": 600, "long": 1000}
    word_count = word_targets.get(length, 600)

    system = "You are an elite newsletter and social media writer. Respond ONLY with valid JSON, no markdown fences."
    prompt = f"""Write publish-ready, high-quality content for:
Topic: "{topic}"
Audience: {audience.get('audience_type', 'Professional')} — {audience.get('messaging_angle', '')}
Tone: {plan.get('tone', 'educational')}
Newsletter body target: ~{word_count} words

Return exactly this JSON:
{{
  "newsletter": {{
    "title": "compelling headline max 12 words",
    "subtitle": "one sentence subheadline",
    "hook": "2-3 sentence grabbing opening paragraph",
    "body": "main content ~{word_count} words with concrete examples, data points, and compelling narrative. Use short paragraphs.",
    "insight": "one powerful key insight or quote-worthy takeaway (1 sentence)",
    "tip": "one specific, immediately actionable tip",
    "cta": "compelling call to action"
  }},
  "linkedin": "complete LinkedIn post 200-300 words with line breaks, emojis where natural, and 3-5 relevant hashtags",
  "twitter": "5-tweet thread formatted as:\\n1/ ...\\n\\n2/ ...\\n\\n3/ ...\\n\\n4/ ...\\n\\n5/ ..."
}}

Make every word count. The newsletter body must be engaging, specific, and genuinely valuable."""
    return call_claude_json(system, prompt, 2500)


def run_optimizer(content: dict, topic: str) -> dict:
    nl = content.get("newsletter", {})
    system = "You are a content optimization and scoring agent. Respond ONLY with valid JSON, no markdown fences."
    prompt = f"""Analyze and score this newsletter content, then provide optimization insights.
Title: "{nl.get('title', '')}"
Hook: "{nl.get('hook', '')}"
Body preview: "{(nl.get('body', ''))[:300]}..."
Topic: "{topic}"

Return exactly this JSON:
{{
  "curiosity_score": 82,
  "clarity_score": 88,
  "virality_score": 75,
  "grade": "A",
  "subject_lines": ["Subject A", "Subject B", "Subject C"],
  "best_send_time": "specific day and time with reasoning",
  "why_it_works": "2-3 sentences explaining psychological and strategic reasons this content will resonate",
  "kpis": "which metrics to track and what good benchmarks look like",
  "next_topics": ["follow-up topic 1", "follow-up topic 2", "follow-up topic 3"],
  "suggestions": ["specific improvement suggestion 1", "specific improvement suggestion 2"]
}}

Scores 60-96 range. Grade A (85+), B (70-84), C (<70). Be honest and specific."""
    return call_claude_json(system, prompt, 800)


# ---------------------------------------------------------------------------
# SSE helper
# ---------------------------------------------------------------------------

def sse_event(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


# ---------------------------------------------------------------------------
# Request/Response models
# ---------------------------------------------------------------------------

class RunRequest(BaseModel):
    goal: str = Field(default="Grow my AI newsletter to 10k subscribers")
    tone: str | None = None
    audience: str | None = None
    length: str = "standard"


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/health")
def health():
    return {"status": "ok", "timestamp": time.time(), "model": MODEL}


@app.get("/")
def root():
    return {
        "service": "Newsletter AI Studio",
        "version": "2.0.0",
        "endpoints": {
            "POST /run/stream": "Full pipeline with SSE streaming (recommended)",
            "POST /run": "Full pipeline blocking",
            "GET /health": "Health check",
        },
    }


@app.post("/run/stream")
async def run_stream(req: RunRequest):
    """Full 6-agent pipeline with real-time SSE progress updates."""

    async def generate() -> AsyncGenerator[str, None]:
        try:
            # Step 1: Planner
            yield sse_event("step", {"step": "planner", "status": "active"})
            await asyncio.sleep(0)
            plan = await asyncio.get_event_loop().run_in_executor(
                None, run_planner, req.goal, req.tone
            )
            yield sse_event("step", {"step": "planner", "status": "done", "data": plan})

            # Step 2: Research
            yield sse_event("step", {"step": "research", "status": "active"})
            await asyncio.sleep(0)
            research = await asyncio.get_event_loop().run_in_executor(
                None, run_research, req.goal
            )
            top_topic = research["topics"][0] if research.get("topics") else {"topic": req.goal}
            yield sse_event("step", {"step": "research", "status": "done", "data": {"topic": top_topic.get("topic")}})

            # Step 3: Audience
            yield sse_event("step", {"step": "audience", "status": "active"})
            await asyncio.sleep(0)
            audience = await asyncio.get_event_loop().run_in_executor(
                None, run_audience, top_topic.get("topic", req.goal), plan, req.audience
            )
            yield sse_event("step", {"step": "audience", "status": "done", "data": {"type": audience.get("audience_type")}})

            # Step 4: Writer
            yield sse_event("step", {"step": "writer", "status": "active"})
            await asyncio.sleep(0)
            content = await asyncio.get_event_loop().run_in_executor(
                None, run_writer, top_topic.get("topic", req.goal), audience, plan, req.length
            )
            yield sse_event("step", {"step": "writer", "status": "done"})

            # Step 5: Optimizer
            yield sse_event("step", {"step": "optimizer", "status": "active"})
            await asyncio.sleep(0)
            scores = await asyncio.get_event_loop().run_in_executor(
                None, run_optimizer, content, top_topic.get("topic", req.goal)
            )
            yield sse_event("step", {"step": "optimizer", "status": "done"})

            # Final result
            result = {
                "plan": plan,
                "topic": top_topic,
                "audience": audience,
                "content": content,
                "scores": scores,
            }
            yield sse_event("result", result)

        except Exception as e:
            yield sse_event("error", {"message": str(e)})

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/run")
async def run_blocking(req: RunRequest):
    """Blocking full pipeline for simple clients."""
    plan = run_planner(req.goal, req.tone)
    research = run_research(req.goal)
    top_topic = research["topics"][0] if research.get("topics") else {"topic": req.goal}
    audience = run_audience(top_topic.get("topic", req.goal), plan, req.audience)
    content = run_writer(top_topic.get("topic", req.goal), audience, plan, req.length)
    scores = run_optimizer(content, top_topic.get("topic", req.goal))
    return {
        "plan": plan,
        "topic": top_topic,
        "audience": audience,
        "content": content,
        "scores": scores,
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
