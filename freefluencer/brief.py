"""Freefluencer — campaign briefs and creator personas.

A campaign can start from a product link, a written brief, or a plain-text
brief file (the original accepts PDF briefs; real PDF parsing is a BYOK slot
— see providers.py — plain text works offline).
"""
from __future__ import annotations

import re
from urllib.parse import urlparse

from .models import Campaign, Persona
from .search import parse_brief, search_creators

PRODUCT_WORDS = {
    "kitchen": "kitchen gadgets", "beauty": "beauty", "skincare": "beauty",
    "fitness": "fitness", "tech": "tech", "gaming": "gaming",
    "fashion": "fashion", "food": "food", "travel": "travel",
    "home": "home", "parenting": "parenting",
}


def brief_from_product_link(link: str) -> dict:
    """Turn a product link into a brief: pull the slug apart for product
    words, price hints and category hints."""
    parsed = urlparse(link)
    path = parsed.path.strip("/").replace("-", " ").replace("_", " ")
    text = f"{parsed.netloc} {path}"
    low = text.lower()
    price = None
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:usd|\$)", low)
    if m:
        price = float(m.group(1))
    categories = []
    for word, niche in PRODUCT_WORDS.items():
        if word in low and niche not in categories:
            categories.append(niche)
    name = path.split("/")[-1].strip().title() if path else parsed.netloc
    brief = f"Product: {name}. "
    if categories:
        brief += f"Category: {', '.join(categories)}. "
    if price:
        brief += f"Price around ${price:.0f}. "
    brief += "Find creators who would genuinely use and review this product."
    return {"link": link, "product_name": name, "categories": categories,
            "price_hint": price, "brief": brief}


def brief_from_text_file(text: str) -> dict:
    """A written or plain-text brief file. (PDF briefs: extract the text
    first — see providers.pdf_to_text — then pass the text here.)"""
    return {"brief": text.strip(), "source": "text"}


def create_campaign(store, name: str, brief: str, product_link: str = "") -> dict:
    campaign = Campaign(
        id=store.next_id("cmp"),
        name=name,
        brief=brief,
        product_link=product_link,
        status="draft",
    ).to_dict()
    store.put("campaigns", campaign)
    return campaign


def build_personas(store, campaign_id: str, brief: str) -> list:
    """Turn a brief into creator personas with sample creators.

    One persona per niche found in the brief (or one general persona).
    Each persona carries up to 3 sample creators from the search.
    """
    intent = parse_brief(brief)
    niches = intent["niches"] or ["general"]
    results = search_creators(store, brief, limit=12)["results"]
    personas = []
    for niche in niches:
        samples = [r["creator"] for r in results
                   if niche == "general" or r["creator"].get("niche") == niche][:3]
        if not samples and results:
            samples = [r["creator"] for r in results[:3]]
        persona = Persona(
            id=store.next_id("per"),
            campaign_id=campaign_id,
            name=f"{niche.title()} creator" if niche != "general" else "General creator",
            description=(
                f"Ideal creator for this campaign: {niche} niche"
                + (f", based in {', '.join(intent['countries'])}" if intent["countries"] else "")
                + (f", {intent['followers_min']:,}–{intent['followers_max']:,} followers"
                   if intent["followers_min"] else "")
                + ". Makes honest, native-feeling content and replies to brands."
            ),
            sample_creator_ids=[c["id"] for c in samples],
        ).to_dict()
        store.put("personas", persona)
        personas.append(persona)
    return personas


def apply_persona_feedback(store, persona_id: str, creator_id: str,
                           verdict: str) -> dict:
    """Mark a sample creator Match / Not a match. 'Not a match' creators are
    excluded from the next shortlist for that campaign."""
    if verdict not in ("match", "not a match"):
        raise ValueError("verdict must be 'match' or 'not a match'")
    persona = store.get("personas", persona_id)
    if not persona:
        raise ValueError("persona not found")
    persona.setdefault("feedback", {})[creator_id] = verdict
    store.put("personas", persona)
    return persona


def refined_shortlist(store, campaign_id: str, brief: str, limit: int = 20) -> list:
    """Shortlist that respects persona feedback: 'not a match' creators are
    removed, 'match' creators are boosted to the top."""
    personas = store.find("personas", campaign_id=campaign_id)
    rejected, boosted = set(), set()
    for persona in personas:
        for creator_id, verdict in (persona.get("feedback") or {}).items():
            if verdict == "not a match":
                rejected.add(creator_id)
            else:
                boosted.add(creator_id)
    results = search_creators(store, brief, limit=limit * 2)["results"]
    kept = [r for r in results if r["creator"]["id"] not in rejected]
    kept.sort(key=lambda r: (r["creator"]["id"] not in boosted, -r["fit"]))
    return kept[:limit]
