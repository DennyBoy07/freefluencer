"""Freefluencer — bulk send.

The original's headline is "Send hundreds at once. Make every pitch
personal." Bulk send drafts a personalised invitation per creator, then
sends the whole shortlist behind one bulk approval, enforcing the original's
caps: 100 free emails/day, then 0.1 credits/email, cap 2,500 emails per
mailbox per day. Sending itself uses the configured transport (mock by
default — real sending needs the user's own SMTP mailbox).
"""
from __future__ import annotations

import datetime as _dt

from . import outreach as outreach_mod
from .store import Store

DAILY_FREE_EMAILS = 100
DAILY_CAP_PER_MAILBOX = 2500


def daily_sent_count(store: Store, date: str | None = None) -> int:
    """How many invitations have been sent today (for cap enforcement)."""
    today = date or _dt.date.today().isoformat()
    count = 0
    for thread in store.all("outreach"):
        last = thread.get("last_sent", "")
        if last.startswith(today):
            count += 1
    return count


def bulk_send(store: Store, deal_ids: list, transport,
              approval_id: str, brand: str = "your brand",
              offer: str = "") -> dict:
    """Send personalised invitations to a whole shortlist at once.

    Requires one approved bulk approval. Creators without a public email are
    skipped (reported, not failed). Respects the daily caps.
    """
    approval = store.get("approvals", approval_id)
    if not approval or approval["status"] != "approved":
        raise PermissionError("bulk sending needs an approved approval first")
    sent, skipped, errors = [], [], []
    for deal_id in deal_ids:
        deal = store.get("deals", deal_id)
        if not deal:
            errors.append({"deal_id": deal_id, "reason": "deal not found"})
            continue
        creator = store.get("creators", deal["creator_id"])
        if not creator:
            errors.append({"deal_id": deal_id, "reason": "creator not found"})
            continue
        if not creator.get("email"):
            skipped.append({"deal_id": deal_id, "creator_id": creator["id"],
                            "reason": "no public email on file"})
            continue
        if daily_sent_count(store) >= DAILY_CAP_PER_MAILBOX:
            errors.append({"deal_id": deal_id,
                           "reason": "daily mailbox cap reached (2,500/day)"})
            continue
        campaign = store.get("campaigns", deal["campaign_id"])
        thread = outreach_mod.start_outreach(store, deal_id, creator,
                                             campaign or {}, brand=brand,
                                             offer=offer)
        try:
            result = outreach_mod.send_invitation(store, thread["id"],
                                                  transport, approval_id)
        except (PermissionError, ValueError) as exc:
            errors.append({"deal_id": deal_id, "reason": str(exc)})
            continue
        sent.append({"deal_id": deal_id, "thread_id": thread["id"],
                     "creator_id": creator["id"],
                     "transport": result["transport"].get("transport")})
    return {"sent": sent, "skipped": skipped, "errors": errors,
            "sent_count": len(sent),
            "free_today_remaining": max(0, DAILY_FREE_EMAILS - daily_sent_count(store))}


def bulk_draft(store: Store, deal_ids: list, brand: str = "your brand",
               offer: str = "") -> list:
    """Draft personalised invitations for a shortlist (nothing sent)."""
    drafts = []
    for deal_id in deal_ids:
        deal = store.get("deals", deal_id)
        if not deal:
            continue
        creator = store.get("creators", deal["creator_id"])
        if not creator:
            continue
        campaign = store.get("campaigns", deal["campaign_id"])
        thread = outreach_mod.start_outreach(store, deal_id, creator,
                                             campaign or {}, brand=brand,
                                             offer=offer)
        drafts.append({"deal_id": deal_id, "thread_id": thread["id"],
                       "creator_id": creator["id"],
                       "draft": thread["history"][0]["text"]})
    return drafts
