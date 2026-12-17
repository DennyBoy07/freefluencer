"""Freefluencer — post performance tracking and comment sentiment.

Track up to 100 post links per campaign, follow views and engagement trends,
and score comment sentiment with a small lexicon. The sentiment score is a
heuristic, not a trained model — that is why it is partial in the parity
table.
"""
from __future__ import annotations

import re

from .models import TrackedPost

POSITIVE = {"love", "amazing", "great", "awesome", "perfect", "excellent",
            "fantastic", "worth", "honest", "best", "beautiful", "helpful",
            "thank", "ordered", "bought", "recommend", "obsessed", "happy",
            "impressed", "brilliant", "superb", "gorgeous", "game changer",
            "lifesaver", "good", "nice", "solid", "smooth"}
NEGATIVE = {"broke", "broken", "expensive", "waste", "disappointed", "bad",
            "terrible", "scam", "fake", "ad", "not impressed", "regret",
            "awful", "poor", "overpriced", "useless", "horrible", "junk",
            "ripoff", "misleading", "defective", "refund"}
# Negation flips the next sentiment word within a short window.
NEGATIONS = {"not", "never", "no", "don't", "didn't", "can't", "won't",
             "isn't", "wasn't", "couldn't", "shouldn't", "nobody", "nothing"}
INTENSIFIERS = {"really", "so", "very", "super", "totally", "absolutely",
                "extremely", "incredibly", "highly"}
POSITIVE_EMOJI = {"😍", "❤️", "🔥", "👏", "😊", "👍", "🎉", "💯", "🙌", "🥰", "😄"}
NEGATIVE_EMOJI = {"😡", "🤮", "😤", "👎", "💩", "😞", "😠", "😢", "😖"}

MAX_TRACKED_POSTS = 100


def _comment_score(comment: str) -> float:
    """Score one comment: lexicon hits, negation windows, intensifiers,
    emoji. Returns a signed score; >0 positive, <0 negative, 0 neutral."""
    low = comment.lower()
    words = re.findall(r"[a-z']+", low)
    score = 0.0
    for i, word in enumerate(words):
        # Negation in the previous 3 words flips this word's polarity.
        window = words[max(0, i - 3):i]
        negated = any(w in NEGATIONS for w in window)
        # An intensifier right before this word strengthens it.
        boosted = 1.5 if i > 0 and words[i - 1] in INTENSIFIERS else 1.0
        if word in POSITIVE:
            score += -1.0 * boosted if negated else 1.0 * boosted
        elif word in NEGATIVE:
            score += 1.0 * boosted if negated else -1.0 * boosted
    for ch in comment:
        if ch in POSITIVE_EMOJI:
            score += 1.0
        elif ch in NEGATIVE_EMOJI:
            score -= 1.0
    # Exclamation emphasis on an already-polar comment.
    if score != 0 and "!" in comment:
        score *= 1.25
    return score


def sentiment_of(comments: list) -> dict:
    """Lexicon sentiment over comment strings, with negation, intensifiers
    and emoji. Still a lexicon, not a trained model — the observable output
    (positive/negative/neutral counts) is the same shape as the original's.
    """
    positive = negative = neutral = 0
    total = 0.0
    for comment in comments:
        score = _comment_score(comment)
        total += score
        if score > 0:
            positive += 1
        elif score < 0:
            negative += 1
        else:
            neutral += 1
    n = max(1, len(comments))
    avg = round(total / n, 2)
    label = "positive" if avg > 0.15 else "negative" if avg < -0.15 else "mixed"
    return {"positive": positive, "negative": negative, "neutral": neutral,
            "score": avg, "label": label}


def track_post(store, deal_id: str, creator_id: str, url: str, views: int = 0,
               likes: int = 0, comments_count: int = 0,
               comments: list | None = None) -> dict:
    existing = store.find("tracked_posts", deal_id=deal_id)
    if len(existing) >= MAX_TRACKED_POSTS:
        raise ValueError("tracking is limited to 100 post links per deal")
    post = TrackedPost(
        id=store.next_id("trk"),
        deal_id=deal_id,
        creator_id=creator_id,
        url=url,
        views=views,
        likes=likes,
        comments_count=comments_count,
        sentiment=sentiment_of(comments or []),
    ).to_dict()
    store.put("tracked_posts", post)
    return post


def update_post_stats(store, post_id: str, views: int, likes: int,
                      comments_count: int, comments: list | None = None) -> dict:
    post = store.get("tracked_posts", post_id)
    if not post:
        raise ValueError("tracked post not found")
    post["views"] = views
    post["likes"] = likes
    post["comments_count"] = comments_count
    if comments is not None:
        post["sentiment"] = sentiment_of(comments)
    store.put("tracked_posts", post)
    return post


def campaign_report(store, campaign_id: str) -> dict:
    """Performance + cost report for a campaign."""
    deals = store.find("deals", campaign_id=campaign_id)
    deal_ids = {d["id"] for d in deals}
    posts = [p for p in store.all("tracked_posts") if p["deal_id"] in deal_ids]
    total_views = sum(p["views"] for p in posts)
    total_likes = sum(p["likes"] for p in posts)
    total_comments = sum(p["comments_count"] for p in posts)
    sentiment = {"positive": 0, "negative": 0, "neutral": 0}
    for p in posts:
        for key in sentiment:
            sentiment[key] += p.get("sentiment", {}).get(key, 0)
    spent = sum((store.get("payouts", d.get("payout_id") or "") or {}).get("amount", 0.0)
                for d in deals if d.get("payout_id"))
    return {
        "campaign_id": campaign_id,
        "creators_contacted": len(deals),
        "posts_tracked": len(posts),
        "total_views": total_views,
        "total_likes": total_likes,
        "total_comments": total_comments,
        "engagement": round((total_likes + total_comments) / max(1, total_views) * 100, 2),
        "sentiment": sentiment,
        "total_paid_usd": round(spent, 2),
        "cost_per_1000_views": round(spent / max(1, total_views) * 1000, 2),
    }
