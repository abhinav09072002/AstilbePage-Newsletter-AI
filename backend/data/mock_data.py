"""
mock_data.py — Built-in dataset for the Newsletter AI system.

HOW TO EXTEND:
  - Replace MOCK_TRENDS with a real API call (e.g., Twitter trends, Google Trends)
  - Replace AUDIENCE with data from your CRM / email list segments
  - Replace PERFORMANCE with real analytics (e.g., Mailchimp, Beehiiv, Buffer stats)
"""

# ---------------------------------------------------------------------------
# Trending topics with engagement scores (0-100)
# Replace with: fetch_trends_from_api() → normalize to same schema
# ---------------------------------------------------------------------------
MOCK_TRENDS: list[dict] = [
    {"topic": "AI startups",        "engagement": 92, "category": "technology"},
    {"topic": "Remote work",         "engagement": 78, "category": "lifestyle"},
    {"topic": "Web3",                "engagement": 65, "category": "technology"},
    {"topic": "Productivity hacks",  "engagement": 85, "category": "self-improvement"},
    {"topic": "Generative AI tools", "engagement": 95, "category": "technology"},
    {"topic": "Creator economy",     "engagement": 80, "category": "business"},
    {"topic": "Mental health at work","engagement": 74, "category": "wellness"},
    {"topic": "No-code platforms",   "engagement": 70, "category": "technology"},
]

# ---------------------------------------------------------------------------
# Audience personas
# Replace with: load_audience_from_crm() or parse email-list tags
# ---------------------------------------------------------------------------
AUDIENCE: list[dict] = [
    {"type": "Founder",    "interest": "startups",        "pain_point": "growth & fundraising",  "preferred_format": "newsletter"},
    {"type": "Developer",  "interest": "AI",              "pain_point": "staying up-to-date",    "preferred_format": "twitter"},
    {"type": "Student",    "interest": "learning",        "pain_point": "career direction",      "preferred_format": "linkedin"},
    {"type": "Marketer",   "interest": "growth",          "pain_point": "ROI on content",        "preferred_format": "linkedin"},
    {"type": "Investor",   "interest": "market trends",   "pain_point": "deal flow signals",     "preferred_format": "newsletter"},
]

# ---------------------------------------------------------------------------
# Historical performance data per topic
# Replace with: analytics_client.get_performance(topic) → same schema
# ---------------------------------------------------------------------------
PERFORMANCE: dict[str, dict] = {
    "AI startups":         {"ctr": 0.12, "likes": 240, "shares": 45,  "open_rate": 0.38},
    "Remote work":         {"ctr": 0.08, "likes": 120, "shares": 22,  "open_rate": 0.31},
    "Web3":                {"ctr": 0.06, "likes":  80, "shares": 15,  "open_rate": 0.27},
    "Productivity hacks":  {"ctr": 0.11, "likes": 200, "shares": 60,  "open_rate": 0.42},
    "Generative AI tools": {"ctr": 0.14, "likes": 310, "shares": 78,  "open_rate": 0.45},
    "Creator economy":     {"ctr": 0.09, "likes": 160, "shares": 38,  "open_rate": 0.35},
    "Mental health at work":{"ctr": 0.07,"likes": 190, "shares": 55,  "open_rate": 0.33},
    "No-code platforms":   {"ctr": 0.10, "likes": 145, "shares": 30,  "open_rate": 0.36},
}

# ---------------------------------------------------------------------------
# Content templates — injected into writer agent prompts
# ---------------------------------------------------------------------------
CONTENT_TEMPLATES = {
    "newsletter": {
        "sections": ["hook", "key_insight", "deep_dive", "actionable_tip", "cta"],
        "word_count": 400,
    },
    "linkedin": {
        "sections": ["hook", "body", "cta"],
        "word_count": 150,
    },
    "twitter": {
        "sections": ["hook", "thread_body", "cta"],
        "word_count": 280,   # per tweet; agent generates a thread
        "thread_length": 5,
    },
}
