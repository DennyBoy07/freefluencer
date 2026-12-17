"""Freefluencer — seeded public-source creator index.

60 creators, generated deterministically (seed 42) from public-style profile
data. These are synthetic sample profiles used to demonstrate and test the
workflow offline. Real users grow the index by importing their own CSV/JSON
lists of public creator profiles (see `freefluencer index import`).

The seed is deliberately small: the original's 60M-profile index is a
proprietary data moat and cannot be matched at scale by a free clone. The
workflow, not the database, is the replicable core.
"""
from __future__ import annotations

import random

NICHES = [
    ("kitchen gadgets", ["kitchen", "cooking", "gadgets", "unboxing"]),
    ("beauty", ["beauty", "skincare", "makeup", "glow"]),
    ("fitness", ["fitness", "workout", "gym", "health"]),
    ("tech", ["tech", "gadgets", "review", "smartphone"]),
    ("gaming", ["gaming", "streamer", "esports", "gameplay"]),
    ("fashion", ["fashion", "style", "outfit", "ootd"]),
    ("food", ["food", "recipe", "cooking", "restaurant"]),
    ("travel", ["travel", "wanderlust", "adventure", "hotel"]),
    ("home", ["home", "decor", "diy", "interior"]),
    ("parenting", ["parenting", "mom", "kids", "family"]),
]

PLATFORMS = ["instagram", "tiktok", "youtube", "x"]
COUNTRIES = ["US", "GB", "IN", "DE", "BR", "JP", "KR", "AU", "CA", "FR"]
COUNTRY_NAMES = {
    "US": "United States", "GB": "United Kingdom", "IN": "India",
    "DE": "Germany", "BR": "Brazil", "JP": "Japan", "KR": "South Korea",
    "AU": "Australia", "CA": "Canada", "FR": "France",
}

FIRST = ["Ava", "Liam", "Maya", "Noah", "Zoe", "Ethan", "Luna", "Mason",
         "Ruby", "Leo", "Ivy", "Owen", "Nora", "Felix", "Amara", "Kai",
         "Sofia", "Dante", "Priya", "Jonas", "Hana", "Marco", "Elena",
         "Tomas", "Aisha", "Ravi", "Chloe", "Diego", "Mira", "Oscar"]
LAST = ["Chen", "Patel", "Garcia", "Kim", "Novak", "Silva", "Tanaka",
        "Muller", "Rossi", "Dubois", "Singh", "Costa", "Berg", "Lopez",
        "Nguyen", "Kaur", "Fischer", "Santos", "Weber", "Ali"]

STYLE_TAGS = ["clean", "cinematic", "fast-cut", "talking-head", "aesthetic",
              "tutorial", "vlog", "review", "comedy", "minimal"]

POSITIVE_COMMENTS = [
    "Love this! Just ordered one.",
    "This is exactly what I needed, thank you!",
    "Amazing quality, totally worth it.",
    "Your reviews are always so honest.",
    "Bought it after watching this, no regrets!",
]
NEGATIVE_COMMENTS = [
    "Mine broke after a week, not impressed.",
    "Way too expensive for what it is.",
    "This feels like an ad, not a review.",
]
NEUTRAL_COMMENTS = [
    "Where did you buy this?",
    "Does it work with the older model?",
    "How long does shipping take?",
]


def _audience(rng: random.Random, country: str) -> dict:
    female = rng.randint(35, 75)
    top = [country]
    others = [c for c in COUNTRIES if c != country]
    rng.shuffle(others)
    top += others[:4]
    return {
        "female_pct": female,
        "male_pct": 100 - female,
        "age_18_24": rng.randint(15, 35),
        "age_25_34": rng.randint(25, 45),
        "age_35_44": rng.randint(10, 25),
        "age_45_plus": rng.randint(5, 20),
        "top_countries": top,
    }


def _fake(rng: random.Random) -> dict:
    real = rng.randint(82, 97)
    infl = rng.randint(1, 6)
    susp = max(0, 100 - real - infl)
    return {"real_pct": real, "influencer_pct": infl, "suspicious_pct": susp}


def _posts(rng: random.Random, niche: str, tags: list, platform: str,
           followers: int) -> list:
    posts = []
    for i in range(3):
        views = max(500, int(followers * rng.uniform(0.05, 0.6)))
        posts.append({
            "title": f"{niche.title()} finds #{i + 1}: honest take",
            "views": views,
            "likes": int(views * rng.uniform(0.03, 0.12)),
            "comments": rng.randint(20, 400),
            "hashtags": [f"#{t}" for t in tags[:2]] + [f"#{niche.split()[0]}"],
            "style_tags": rng.sample(STYLE_TAGS, 2),
            "platform": platform,
        })
    return posts


def seed_creators(count: int = 60) -> list:
    """Return `count` deterministic sample creator dicts."""
    rng = random.Random(42)
    creators = []
    used_handles: set = set()
    for i in range(count):
        niche, tags = NICHES[i % len(NICHES)]
        platform = PLATFORMS[(i // len(NICHES)) % len(PLATFORMS)]
        country = COUNTRIES[rng.randrange(len(COUNTRIES))]
        first, last = FIRST[rng.randrange(len(FIRST))], LAST[rng.randrange(len(LAST))]
        handle = f"{first.lower()}{last.lower()}{i}"
        while handle in used_handles:
            handle += "x"
        used_handles.add(handle)
        followers = int(10_000 * (1.6 ** rng.randint(0, 9)))
        followers = min(followers, 520_000)
        engagement = round(rng.uniform(1.2, 7.8), 2)
        avg_views = max(800, int(followers * rng.uniform(0.08, 0.45)))
        median_views = int(avg_views * rng.uniform(0.6, 0.95))
        has_email = rng.random() < 0.72
        comments = (
            rng.sample(POSITIVE_COMMENTS, 3)
            + rng.sample(NEUTRAL_COMMENTS, 2)
            + (rng.sample(NEGATIVE_COMMENTS, 1) if rng.random() < 0.4 else [])
        )
        creators.append({
            "id": f"cr-{i + 1:03d}",
            "handle": handle,
            "platform": platform,
            "display_name": f"{first} {last}",
            "niche": niche,
            "country": country,
            "language": "en",
            "followers": followers,
            "engagement_rate": engagement,
            "avg_views": avg_views,
            "median_views": median_views,
            "email": f"hello@{handle}.com" if has_email else None,
            "audience": _audience(rng, country),
            "fake": _fake(rng),
            "posts": _posts(rng, niche, tags, platform, followers),
            "comments_sample": comments,
        })
    return creators


def seed(store) -> int:
    """Seed the store's creator collection if it is empty. Returns count added."""
    if store.all("creators"):
        return 0
    creators = seed_creators()
    for creator in creators:
        store.put("creators", creator)
    return len(creators)
