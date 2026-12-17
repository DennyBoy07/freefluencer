"""Freefluencer — native workflow integrations.

The original integrates with Slack, n8n, Make and Clay. A generic webhook
already existed; this module adds per-platform native connectors with the
payload each platform expects, so events land formatted correctly instead of
as a bare JSON dump.

- Slack: Block Kit message via an Incoming Webhook URL.
- n8n: POST to an n8n Webhook-node trigger URL.
- Make: POST to a Make custom-webhook URL.
- Clay: webhook payload in Clay's expected event shape.

All connectors are plain HTTP POSTs (stdlib only). No key is stored here —
the webhook URL itself is the credential and lives in the local store.
"""
from __future__ import annotations

import json
import urllib.request

from .store import Store

PLATFORMS = ("slack", "n8n", "make", "clay")


def _post_json(url: str, payload: dict, timeout: int = 10) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return {"ok": True, "status": resp.status}


def slack_payload(event: str, payload: dict) -> dict:
    """Block Kit message for a Slack incoming webhook."""
    title = {
        "deal.created": "New deal created",
        "deal.contacted": "Creator contacted",
        "deal.replied": "Creator replied",
        "payout.requested": "Payout requested",
        "payout.sent": "Payout sent",
        "campaign.done": "Campaign finished",
    }.get(event, event)
    fields = []
    for key, value in payload.items():
        if key in ("event",):
            continue
        fields.append({"type": "mrkdwn", "text": f"*{key}:* {value}"})
    return {"blocks": [
        {"type": "header",
         "text": {"type": "plain_text", "text": f"Freefluencer — {title}"}},
        {"type": "section", "fields": fields[:10]},
    ]}


def n8n_payload(event: str, payload: dict) -> dict:
    """n8n Webhook node receives the event as a flat JSON body."""
    return {"event": event, "source": "freefluencer", **payload}


def make_payload(event: str, payload: dict) -> dict:
    """Make custom webhook: same flat shape, plus a run marker."""
    return {"event": event, "source": "freefluencer", **payload}


def clay_payload(event: str, payload: dict) -> dict:
    """Clay webhook: event + record fields Clay can map to columns."""
    return {"event": event, "record": payload}


PAYLOAD_BUILDERS = {
    "slack": slack_payload,
    "n8n": n8n_payload,
    "make": make_payload,
    "clay": clay_payload,
}


def register_integration(store: Store, platform: str, url: str,
                         events: list | None = None) -> dict:
    """Register a native connector (Slack / n8n / Make / Clay webhook URL)."""
    if platform not in PLATFORMS:
        raise ValueError(f"platform must be one of {PLATFORMS}")
    if not url.startswith("https://") and not url.startswith(
            ("http://127.0.0.1", "http://localhost")):
        raise ValueError("integration URL must be https:// (http:// is allowed "
                         "only for localhost test servers)")
    row = {"id": store.next_id("int"), "platform": platform, "url": url,
           "events": events or ["deal.*", "payout.*", "campaign.*"]}
    store.put("integrations", row)
    return row


def notify_integrations(store: Store, event: str, payload: dict) -> list:
    """POST the event to every registered native connector whose event
    filter matches. Failures are recorded, never raised."""
    results = []
    for integration in store.all("integrations"):
        events = integration.get("events", [])
        if not any(event == e or (e.endswith(".*") and event.startswith(e[:-2]))
                   for e in events):
            continue
        builder = PAYLOAD_BUILDERS[integration["platform"]]
        try:
            resp = _post_json(integration["url"], builder(event, payload))
            results.append({"platform": integration["platform"],
                            "url": integration["url"], **resp})
        except Exception as exc:  # noqa: BLE001 — record and continue
            results.append({"platform": integration["platform"],
                            "url": integration["url"], "ok": False,
                            "error": str(exc)})
    return results
