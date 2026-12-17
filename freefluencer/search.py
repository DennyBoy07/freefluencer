"""Freefluencer — creator discovery.

Brief parsing, fit-ranked search (Flash and Deep modes), lookalike search,
keyword/hashtag post search, competitor analysis, email lookup and index
import/export. Works entirely on the local index — no live platform calls.
"""
from __future__ import annotations

import csv
import io
import json
import re

from .models import Creator

PLATFORMS = ("instagram", "tiktok", "youtube", "x")

# Country words the brief parser recognises.
COUNTRY_WORDS = {
    "us": "US", "usa": "US", "america": "US", "american": "US",
    "uk": "GB", "britain": "GB", "british": "GB", "england": "GB",
    "india": "IN", "indian": "IN",
    "germany": "DE", "german": "DE",
    "brazil": "BR", "brazilian": "BR",
    "japan": "JP", "japanese": "JP",
    "korea": "KR", "korean": "KR",
    "australia": "AU", "australian": "AU",
    "canada": "CA", "canadian": "CA",
    "france": "FR", "french": "FR",
}

NICHE_WORDS = {
    "kitchen": "kitchen gadgets", "cooking": "kitchen gadgets",
    "gadget": "kitchen gadgets", "unboxing": "kitchen gadgets",
    "beauty": "beauty", "skincare": "beauty", "makeup": "beauty",
    "fitness": "fitness", "workout": "fitness", "gym": "fitness",
    "tech": "tech", "smartphone": "tech",
    "gaming": "gaming", "gamer": "gaming", "esports": "gaming",
    "fashion": "fashion", "style": "fashion", "outfit": "fashion",
    "food": "food", "recipe": "food", "restaurant": "food",
    "travel": "travel", "wanderlust": "travel",
    "home": "home", "decor": "home", "diy": "home",
    "parenting": "parenting", "mom": "parenting", "kids": "parenting",
}

FOLLOWER_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(k|m|thousand|million)?\s*(?:to|-|–)\s*"
    r"(\d+(?:\.\d+)?)\s*(k|m|thousand|million)?\s*(?:followers|subs)?",
    re.IGNORECASE,
)
SINGLE_FOLLOWER_RE = re.compile(
    r"(?:over|above|at least|more than|>)\s*(\d+(?:\.\d+)?)\s*(k|m|thousand|million)",
    re.IGNORECASE,
)


def _mult(unit: str | None) -> int:
    if not unit:
        return 1
    unit = unit.lower()
    if unit in ("k", "thousand"):
        return 1_000
    if unit in ("m", "million"):
        return 1_000_000
    return 1


def parse_brief(text: str) -> dict:
    """Extract structured intent from a one-sentence creator brief.

    Returns {"niches": [...], "countries": [...], "platforms": [...],
    "followers_min": int|None, "followers_max": int|None,
    "keywords": [...]}.
    """
    low = text.lower()
    words = re.findall(r"[a-z0-9]+", low)
    niches = []
    for word in words:
        niche = NICHE_WORDS.get(word)
        if niche and niche not in niches:
            niches.append(niche)
    countries = []
    for word in words:
        code = COUNTRY_WORDS.get(word)
        if code and code not in countries:
            countries.append(code)
    platforms = [p for p in PLATFORMS if p != "x" and p in low]
    if re.search(r"\bx\b", low) or "twitter" in low:
        platforms.append("x")
    followers_min = followers_max = None
    m = FOLLOWER_RE.search(text)
    if m:
        followers_min = int(float(m.group(1)) * _mult(m.group(2)))
        followers_max = int(float(m.group(3)) * _mult(m.group(4)))
    else:
        m = SINGLE_FOLLOWER_RE.search(text)
        if m:
            followers_min = int(float(m.group(1)) * _mult(m.group(2)))
    keywords = [w for w in words if w not in NICHE_WORDS and w not in COUNTRY_WORDS
                and w not in PLATFORMS and len(w) > 2]
    return {
        "niches": niches,
        "countries": countries,
        "platforms": platforms,
        "followers_min": followers_min,
        "followers_max": followers_max,
        "keywords": keywords,
    }


def fit_score(creator: dict, intent: dict) -> float:
    """0–100 fit score of a creator against parsed brief intent."""
    score = 0.0
    if intent["niches"]:
        if creator.get("niche") in intent["niches"]:
            score += 45.0
        elif any(n.split()[0] in creator.get("niche", "") for n in intent["niches"]):
            score += 20.0
    else:
        score += 15.0  # no niche asked: neutral
    if intent["countries"]:
        if creator.get("country") in intent["countries"]:
            score += 20.0
    else:
        score += 8.0
    if intent["platforms"]:
        if creator.get("platform") in intent["platforms"]:
            score += 15.0
    else:
        score += 6.0
    fmin, fmax = intent["followers_min"], intent["followers_max"]
    followers = creator.get("followers", 0)
    if fmin is not None and fmax is not None:
        if fmin <= followers <= fmax:
            score += 15.0
        elif followers < fmin:
            score += max(0.0, 15.0 - (fmin - followers) / max(fmin, 1) * 15.0)
        else:
            score += max(0.0, 15.0 - (followers - fmax) / max(fmax, 1) * 15.0)
    elif fmin is not None:
        score += 15.0 if followers >= fmin else 5.0
    else:
        score += 5.0
    # Engagement quality is a small tie-breaker.
    score += min(5.0, creator.get("engagement_rate", 0.0))
    return round(min(100.0, score), 1)


def search_creators(store, brief: str, mode: str = "flash",
                    limit: int = 20) -> list:
    """Rank creators by fit for a brief. `mode` is "flash" (cached index)
    or "deep" (index + re-read of stored post data, same results offline).

    Deep Search is not available on X in the original, so a deep search that
    asks for X only returns flash results and flags that.
    """
    intent = parse_brief(brief)
    creators = store.all("creators")
    deep_on_x = False
    if mode == "deep" and intent["platforms"] == ["x"]:
        deep_on_x = True
        mode = "flash"
    ranked = []
    for creator in creators:
        if intent["platforms"] and creator.get("platform") not in intent["platforms"]:
            continue
        ranked.append((fit_score(creator, intent), creator))
    ranked.sort(key=lambda pair: (-pair[0], -pair[1].get("followers", 0)))
    results = [{"creator": c, "fit": s} for s, c in ranked[:limit]]
    return {"results": results, "intent": intent, "mode": mode,
            "deep_on_x_unavailable": deep_on_x}


def lookalike(store, creator_id: str, limit: int = 10) -> list:
    """Find creators similar to one you like: same niche first, then same
    country, audience and style overlap."""
    base = store.get("creators", creator_id)
    if not base:
        return []
    scored = []
    for creator in store.all("creators"):
        if creator["id"] == creator_id:
            continue
        score = 0.0
        if creator.get("niche") == base.get("niche"):
            score += 40.0
        if creator.get("country") == base.get("country"):
            score += 20.0
        if creator.get("platform") == base.get("platform"):
            score += 10.0
        base_styles = {t for p in base.get("posts", []) for t in p.get("style_tags", [])}
        cand_styles = {t for p in creator.get("posts", []) for t in p.get("style_tags", [])}
        score += 15.0 * len(base_styles & cand_styles) / max(1, len(base_styles))
        score += min(15.0, creator.get("engagement_rate", 0.0) * 2)
        scored.append((round(score, 1), creator))
    scored.sort(key=lambda pair: (-pair[0], -pair[1].get("followers", 0)))
    return [{"creator": c, "similarity": s} for s, c in scored[:limit]]


def keyword_search(store, keyword: str, limit: int = 20) -> list:
    """Search stored posts by keyword in title/hashtags."""
    needle = keyword.lower().lstrip("#")
    out = []
    for creator in store.all("creators"):
        for post in creator.get("posts", []):
            hay = (post.get("title", "") + " " + " ".join(post.get("hashtags", []))).lower()
            if needle in hay:
                out.append({"creator": creator, "post": post})
                break
    return out[:limit]


def hashtag_search(store, hashtag: str, limit: int = 20) -> list:
    """Hashtag search — Instagram and TikTok only, like the original."""
    tag = "#" + hashtag.lower().lstrip("#")
    out = []
    for creator in store.all("creators"):
        if creator.get("platform") not in ("instagram", "tiktok"):
            continue
        for post in creator.get("posts", []):
            if tag in [h.lower() for h in post.get("hashtags", [])]:
                out.append({"creator": creator, "post": post})
                break
    return out[:limit]


def thumbnail_search(store, style_tags: list, limit: int = 10,
                     vision_provider: str | None = None,
                     image_b64: str | None = None) -> list:
    """Thumbnail-style search. Tag-based by default; with a BYOK vision
    provider and a thumbnail image, the model returns style tags first and
    matching proceeds from those tags."""
    if vision_provider and image_b64:
        from .providers import describe_image
        vision_tags = describe_image(vision_provider, image_b64)
        if vision_tags:
            style_tags = vision_tags
    wanted = {t.lower() for t in style_tags}
    scored = []
    for creator in store.all("creators"):
        tags = {t.lower() for p in creator.get("posts", []) for t in p.get("style_tags", [])}
        overlap = len(wanted & tags)
        if overlap:
            scored.append((overlap, creator))
    scored.sort(key=lambda pair: (-pair[0], -pair[1].get("followers", 0)))
    return [{"creator": c, "style_matches": n} for n, c in scored[:limit]]


def competitor_analysis(store, competitor: str, limit: int = 10) -> list:
    """Find creators and posts linked to a competitor (name/website/brief)."""
    needle = competitor.lower().strip()
    needle = needle.replace("https://", "").replace("http://", "").replace("www.", "")
    needle = needle.split("/")[0].split(".")[0]
    out = []
    for creator in store.all("creators"):
        for post in creator.get("posts", []):
            hay = (post.get("title", "") + " " + " ".join(post.get("hashtags", []))).lower()
            if needle and needle in hay:
                out.append({"creator": creator, "post": post, "competitor": competitor})
                break
    # Fallback: same-niche creators are the competitor's likely pool.
    if not out:
        intent = parse_brief(competitor)
        for creator in store.all("creators"):
            if intent["niches"] and creator.get("niche") in intent["niches"]:
                out.append({"creator": creator, "post": creator["posts"][0] if creator.get("posts") else {},
                            "competitor": competitor, "note": "same-niche pool"})
            if len(out) >= limit:
                break
    return out[:limit]


def lookup_email(store, creator_id: str) -> dict:
    """Public business-email lookup for one creator."""
    creator = store.get("creators", creator_id)
    if not creator:
        return {"found": False, "reason": "creator not found"}
    email = creator.get("email")
    return {"found": bool(email), "email": email, "creator_id": creator_id}


def bulk_email_lookup(store, creator_ids: list) -> list:
    """Bulk lookup, up to 500 profile links at once (original's limit)."""
    if len(creator_ids) > 500:
        raise ValueError("bulk lookup is limited to 500 creators at once")
    return [lookup_email(store, cid) for cid in creator_ids]


def reverse_email_lookup(store, email: str) -> dict | None:
    """Find a creator from an email address."""
    for creator in store.all("creators"):
        if (creator.get("email") or "").lower() == email.lower():
            return creator
    return None


def import_creators_csv(store, text: str) -> dict:
    """Import public creator profiles from CSV text.

    Columns: handle, platform, display_name, niche, country, followers,
    engagement_rate, email (optional). Returns {"imported": n, "errors": [...]}.
    """
    reader = csv.DictReader(io.StringIO(text))
    imported, errors = 0, []
    existing = {c["id"] for c in store.all("creators")}
    for row_no, row in enumerate(reader, start=2):
        try:
            handle = (row.get("handle") or "").strip()
            platform = (row.get("platform") or "").strip().lower()
            if not handle or platform not in PLATFORMS:
                errors.append(f"row {row_no}: handle/platform missing or invalid")
                continue
            creator_id = f"imp-{handle}-{platform}"
            if creator_id in existing:
                errors.append(f"row {row_no}: {handle} already imported")
                continue
            creator = Creator(
                id=creator_id,
                handle=handle,
                platform=platform,
                display_name=(row.get("display_name") or handle).strip(),
                niche=(row.get("niche") or "general").strip().lower(),
                country=(row.get("country") or "US").strip().upper(),
                followers=int(float(row.get("followers") or 0)),
                engagement_rate=float(row.get("engagement_rate") or 0.0),
                email=(row.get("email") or "").strip() or None,
            ).to_dict()
            creator["avg_views"] = 0
            creator["median_views"] = 0
            creator["audience"] = {}
            creator["fake"] = {}
            creator["posts"] = []
            creator["comments_sample"] = []
            store.put("creators", creator)
            existing.add(creator_id)
            imported += 1
        except (ValueError, TypeError) as exc:
            errors.append(f"row {row_no}: {exc}")
    return {"imported": imported, "errors": errors}


def refresh_index(store, updates: dict) -> dict:
    """Apply updated public metrics to the local index — the "live refresh"
    behind Deep Search. `updates` maps creator id to a dict of public
    metrics (followers, engagement_rate, avg_views, median_views) gathered
    from public sources. Returns counts of updated / unknown ids."""
    updated, unknown = 0, []
    allowed = ("followers", "engagement_rate", "avg_views", "median_views")
    for creator_id, metrics in updates.items():
        creator = store.get("creators", creator_id)
        if not creator:
            unknown.append(creator_id)
            continue
        for key in allowed:
            if key in metrics:
                creator[key] = metrics[key]
        store.put("creators", creator)
        updated += 1
    return {"updated": updated, "unknown": unknown}


def export_creators_csv(store, creator_ids: list | None = None) -> str:
    """Export creators as CSV (Google Sheets-compatible)."""
    creators = store.all("creators")
    if creator_ids is not None:
        wanted = set(creator_ids)
        creators = [c for c in creators if c["id"] in wanted]
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["handle", "platform", "display_name", "niche", "country",
                     "followers", "engagement_rate", "email", "avg_views",
                     "median_views"])
    for c in creators:
        writer.writerow([c.get("handle"), c.get("platform"), c.get("display_name"),
                         c.get("niche"), c.get("country"), c.get("followers"),
                         c.get("engagement_rate"), c.get("email") or "",
                         c.get("avg_views"), c.get("median_views")])
    return buf.getvalue()


def export_creators_json(store, creator_ids: list | None = None) -> str:
    creators = store.all("creators")
    if creator_ids is not None:
        wanted = set(creator_ids)
        creators = [c for c in creators if c["id"] in wanted]
    return json.dumps(creators, indent=2)
