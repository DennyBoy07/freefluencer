"""Freefluencer — negotiation: extract quotes from replies, draft counters.

The original pulls the fee, payment schedule, deliverables and usage terms
out of a creator's reply and drafts the next email toward your target price.
Every price waits for your approval before it is sent, and follow-ups never
offer a new price on their own — the same rules apply here.
"""
from __future__ import annotations

import re

from .providers import generate_or_template

MONEY_RE = re.compile(
    r"(?:\$|€|£|usd|eur|gbp)\s?(\d[\d,]*\.?\d*)|(\d[\d,]*\.?\d*)\s?(?:usd|eur|gbp|dollars|pounds|euros)",
    re.IGNORECASE,
)
DELIVERABLE_WORDS = ["video", "reel", "post", "story", "stories", "tiktok",
                     "short", "unboxing", "review", "mention", "link in bio"]
TERM_WORDS = {"usage": ["usage", "rights", "license", "whitelisting", "paid ads"],
              "exclusivity": ["exclusivity", "exclusive"],
              "schedule": ["upfront", "50%", "net 30", "net 15", "on delivery",
                           "before posting", "after posting"]}


def extract_quote(reply_text: str) -> dict:
    """Pull fee, payment schedule, deliverables and usage terms from a reply."""
    text = reply_text
    fee = None
    amounts = []
    for m in MONEY_RE.finditer(text):
        raw = m.group(1) or m.group(2)
        try:
            amounts.append(float(raw.replace(",", "")))
        except ValueError:
            pass
    if amounts:
        fee = max(amounts)  # the headline rate is usually the largest figure
    low = text.lower()
    deliverables = sorted({w for w in DELIVERABLE_WORDS if w in low})
    terms: dict = {}
    for key, words in TERM_WORDS.items():
        hits = [w for w in words if w in low]
        if hits:
            terms[key] = hits
    return {"fee": fee, "amounts_found": amounts,
            "deliverables": deliverables, "terms": terms,
            "raw": reply_text}


def draft_counter(creator: dict, quote: dict, target_price: float,
                  provider: str | None = None) -> str:
    """Draft the next negotiation email toward the target price.

    The draft never commits a price by itself — it is a draft for review.
    """
    quoted = quote.get("fee")
    if quoted and quoted > target_price:
        ask = (f"We love your work and would like to meet in the middle — "
               f"would ${target_price:,.0f} work for the deliverables?")
    elif quoted:
        ask = (f"Your rate of ${quoted:,.0f} works for us — shall we lock it "
               f"in and move to a contract?")
    else:
        ask = (f"Could you share your rate for this? Our budget for the "
               f"collaboration is around ${target_price:,.0f}.")
    deliverables = ", ".join(quote.get("deliverables") or ["a video post"])
    template = (
        f"Hi {creator.get('display_name', creator.get('handle'))},\n\n"
        f"Thanks for getting back to us — {deliverables} sounds great.\n\n"
        f"{ask}\n\n"
        f"Happy to discuss timing and usage rights once we agree on the fee.\n\n"
        f"Best regards"
    )
    prompt = (
        f"Draft a polite negotiation email to influencer "
        f"{creator.get('display_name')} ({creator.get('niche')} niche). "
        f"Their quoted fee is {quoted}, our target price is ${target_price:,.0f}, "
        f"deliverables: {deliverables}. Keep it warm, professional, and do not "
        f"commit to any price beyond the target."
    )
    return generate_or_template(provider, prompt, template)
