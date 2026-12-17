"""Freefluencer — creator vetting.

Audience reports and fake-follower checks. The audience report is rendered
from stored audience data. The fake-follower check is a multi-signal
heuristic — engagement vs platform norms, views/follower ratio, median vs
average consistency, and (for YouTube) commenter analysis, mirroring how
the original analyses commenters on YouTube because it has no public
follower list there. It is NOT a live follower-graph analysis on IG/TT
(only the platforms have that data), so it stays partial in the parity
table — but the heuristic now reports every signal it used.
"""
from __future__ import annotations

import re

# Healthy engagement bands per platform (percent) from public benchmarks.
ENGAGEMENT_NORMS = {
    "instagram": (1.0, 4.0),
    "tiktok": (2.0, 6.0),
    "youtube": (1.0, 4.0),
    "x": (0.3, 1.5),
}

GENERIC_COMMENT_RE = re.compile(
    r"^(nice|great|awesome|cool|love it|amazing|good|🔥|❤️|👏|👍|😍|wow|"
    r"beautiful|perfect|best)[\s!.,]*$", re.IGNORECASE)


def _band_score(value: float, low: float, high: float) -> float:
    """0–100: full marks inside the healthy band, falling off outside it."""
    if low <= value <= high:
        return 100.0
    if value < low:
        return max(0.0, 100.0 * value / low)
    return max(0.0, 100.0 - (value - high) / max(high, 0.1) * 40.0)


def _heuristic_fake_score(creator: dict) -> dict:
    """Multi-signal fake-follower estimate from public signals.

    Signals: engagement vs platform norm, views/follower ratio, median vs
    average view consistency, and (YouTube) generic-comment ratio among
    sampled comments. Each signal is reported so the score is auditable.
    """
    platform = creator.get("platform", "instagram")
    followers = max(1, creator.get("followers", 0))
    engagement = creator.get("engagement_rate", 0.0)
    avg_views = creator.get("avg_views") or 0
    median_views = creator.get("median_views") or 0

    low, high = ENGAGEMENT_NORMS.get(platform, (1.0, 4.0))
    eng_score = _band_score(engagement, low, high)

    view_ratio = avg_views / followers if followers else 0.0
    # Healthy: a real audience watches 5–60% of the follower base per post.
    view_score = _band_score(view_ratio * 100, 5.0, 60.0)

    consistency = 100.0
    if avg_views > 0:
        consistency = min(100.0, median_views / avg_views * 100.0)

    # YouTube: the original analyses commenters (no public follower list).
    # Generic one-word comments suggest bought engagement.
    comments = creator.get("comments_sample") or []
    generic = sum(1 for c in comments if GENERIC_COMMENT_RE.match(c.strip()))
    commenter_score = 100.0
    if comments:
        commenter_score = 100.0 * (1.0 - generic / len(comments))

    weights = {"engagement": 0.35, "views": 0.25, "consistency": 0.2,
               "commenters": 0.2}
    real = round(
        weights["engagement"] * eng_score
        + weights["views"] * view_score
        + weights["consistency"] * consistency
        + weights["commenters"] * commenter_score, 1)
    real = max(55.0, min(98.0, real))
    suspicious = round(max(1.0, 100.0 - real - 3.0), 1)
    influencer = round(100.0 - real - suspicious, 1)
    return {
        "real_pct": real,
        "influencer_pct": influencer,
        "suspicious_pct": suspicious,
        "method": "heuristic-v2",
        "signals": {
            "engagement_vs_norm": round(eng_score, 1),
            "views_per_follower": round(view_ratio, 3),
            "view_consistency": round(consistency, 1),
            "commenter_quality": round(commenter_score, 1),
        },
    }


def audience_report(store, creator_id: str) -> dict:
    """Audience report: gender split, age buckets, top 10 countries."""
    creator = store.get("creators", creator_id)
    if not creator:
        return {"ok": False, "reason": "creator not found"}
    audience = creator.get("audience") or {}
    if not audience:
        return {"ok": False, "reason": "no audience data for this creator",
                "creator_id": creator_id}
    return {
        "ok": True,
        "creator_id": creator_id,
        "female_pct": audience.get("female_pct"),
        "male_pct": audience.get("male_pct"),
        "age_18_24": audience.get("age_18_24"),
        "age_25_34": audience.get("age_25_34"),
        "age_35_44": audience.get("age_35_44"),
        "age_45_plus": audience.get("age_45_plus"),
        "top_countries": audience.get("top_countries", [])[:10],
    }


def fake_follower_report(store, creator_id: str) -> dict:
    """Fake-follower check. NOT available for X — like the original."""
    creator = store.get("creators", creator_id)
    if not creator:
        return {"ok": False, "reason": "creator not found"}
    if creator.get("platform") == "x":
        return {"ok": False, "reason": "fake-follower checks are not available for X",
                "creator_id": creator_id, "platform": "x"}
    stored = creator.get("fake") or {}
    if stored:
        return {"ok": True, "creator_id": creator_id,
                "real_pct": stored.get("real_pct"),
                "influencer_pct": stored.get("influencer_pct"),
                "suspicious_pct": stored.get("suspicious_pct"),
                "method": "stored-report"}
    score = _heuristic_fake_score(creator)
    score.update({"ok": True, "creator_id": creator_id})
    return score


def views_summary(creator: dict) -> dict:
    """Average + median views, so one viral post cannot hide a weak channel."""
    return {"avg_views": creator.get("avg_views", 0),
            "median_views": creator.get("median_views", 0)}
