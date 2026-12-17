"""Freefluencer — credits, team and integrations.

Credits: the original charges credits per action and never lets them expire.
This clone is free by default — zero credits charged, ever. The usage ledger
records every action with what the original would have charged, so the saving
is visible.

Team: a local workspace with members and roles. Unlimited seats (free).
Shared shortlists de-duplicate across members, so two colleagues never email
the same creator twice.

Integrations: a generic webhook notifier (Slack / n8n / Make / Clay all accept
webhooks) plus the CSV/JSON exports. No native per-platform connectors yet.
"""
from __future__ import annotations

import json
import urllib.request

from .models import Member

# What the original charges per action (published credit rates, Dec 2026).
CREDIT_RATES = {
    "flash_search": 0.5,      # 1 credit per 2 creators
    "deep_search": 1.0,       # 1 credit per creator
    "email_lookup": 0.5,      # per valid creator link
    "audience_report": 40.0,
    "fake_follower_check": 30.0,
    "automation_per_creator": 25.0,
    "bulk_email": 0.1,        # per email after the 100 free/day
}


def log_usage(store, action: str, units: int = 1, note: str = "") -> dict:
    """Record an action in the usage ledger with its would-be credit cost."""
    rate = CREDIT_RATES.get(action, 0.0)
    row = {"id": store.next_id("use"), "kind": "usage", "action": action,
           "units": units, "would_be_credits": round(rate * units, 2),
           "charged_credits": 0, "note": note}
    store.put("usage", row)
    return row


def usage_summary(store) -> dict:
    rows = [r for r in store.all("usage") if r.get("kind") == "usage"]
    would_be = round(sum(r.get("would_be_credits", 0.0) for r in rows), 2)
    return {"actions_logged": len(rows), "would_be_credits": would_be,
            "charged_credits": 0, "saved_usd_at_59_per_3000": round(would_be / 3000 * 59, 2)}


def add_member(store, name: str, email: str, role: str = "member") -> dict:
    if role not in ("owner", "member"):
        raise ValueError("role must be 'owner' or 'member'")
    member = Member(id=store.next_id("mem"), name=name, email=email,
                    role=role).to_dict()
    store.put("members", member)
    return member


def dedup_shortlist(store, campaign_id: str, creator_ids: list) -> dict:
    """Team-shared de-duplication: drop creators already shortlisted for this
    campaign by any member, so colleagues never email the same creator twice."""
    existing = set()
    for deal in store.find("deals", campaign_id=campaign_id):
        existing.add(deal["creator_id"])
    fresh = [cid for cid in creator_ids if cid not in existing]
    return {"kept": fresh, "dropped_duplicates": sorted(existing & set(creator_ids))}


def add_webhook(store, url: str, events: list | None = None) -> dict:
    row = {"id": store.next_id("whk"), "url": url,
           "events": events or ["deal.*", "payout.*"]}
    store.put("webhooks", row)
    return row


def notify_webhooks(store, event: str, payload: dict) -> list:
    """POST a JSON event to every registered webhook (Slack/n8n/Make/Clay
    all accept webhooks). Failures are recorded, never raised."""
    results = []
    for hook in store.all("webhooks"):
        events = hook.get("events", [])
        if not any(event == e or (e.endswith(".*") and event.startswith(e[:-2]))
                   for e in events):
            continue
        try:
            data = json.dumps({"event": event, **payload}).encode("utf-8")
            req = urllib.request.Request(hook["url"], data=data, method="POST")
            req.add_header("Content-Type", "application/json")
            with urllib.request.urlopen(req, timeout=10) as resp:
                results.append({"url": hook["url"], "ok": True,
                                "status": resp.status})
        except Exception as exc:  # noqa: BLE001 — record and continue
            results.append({"url": hook["url"], "ok": False, "error": str(exc)})
    return results
