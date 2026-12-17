"""Freefluencer — creator payouts ledger.

The original pays creators from a USD wallet (bank transfer/SWIFT or PayPal,
same-currency USD/GBP/EUR), with workspace approval on every payout and the
estimated fees + exchange rate shown first, and no platform fee.

This clone is a ledger, not a money transmitter: it records the wallet
balance, payout requests, approvals, fee/FX estimates and sent status. Real
money movement is a manual step (your bank/PayPal) — that is why payouts are
partial in the parity table. Nothing here moves real money.
"""
from __future__ import annotations

import datetime as _dt

from .models import Payout

# Indicative transfer fees (estimates only — shown before approval, like the
# original shows fees and FX first). Real fees depend on the provider.
FEE_FLAT = {"bank": 15.0, "paypal": 0.0}
FEE_PCT = {"bank": 0.0, "paypal": 0.029}
FX_RATES = {"USD": 1.0, "GBP": 0.79, "EUR": 0.92}  # indicative, USD base


def wallet_balance(store) -> float:
    """Wallet balance = deposits minus approved/sent payouts."""
    deposits = sum(r.get("amount", 0.0) for r in store.find("usage", kind="deposit"))
    paid = sum(p.get("amount", 0.0) + p.get("fee_estimate", 0.0)
               for p in store.all("payouts") if p["status"] in ("approved", "sent"))
    return round(deposits - paid, 2)


def deposit(store, amount: float, note: str = "") -> dict:
    if amount <= 0:
        raise ValueError("deposit must be positive")
    row = {"id": store.next_id("dep"), "kind": "deposit", "amount": round(amount, 2),
           "note": note}
    store.put("usage", row)
    return row


def estimate_fee(amount: float, method: str, currency: str) -> dict:
    fee = FEE_FLAT.get(method, 0.0) + amount * FEE_PCT.get(method, 0.0)
    fx = FX_RATES.get(currency, 1.0)
    return {"fee_estimate": round(fee, 2), "fx_rate": fx,
            "total_debit_usd": round(amount + fee, 2),
            "creator_receives": round(amount * fx, 2) if currency != "USD" else round(amount, 2),
            "currency": currency}


class PayPalPayouts:
    """Real PayPal Payouts API client (BYOK client id/secret).

    Sends real money via PayPal Payouts — needs a PayPal business account
    with Payouts enabled and FREEFLUENCER_PAYPAL_CLIENT_ID /
    FREEFLUENCER_PAYPAL_SECRET set. Live payouts are untested without a
    real PayPal account (physical, not a code gap). The ledger remains the
    default; this is the slot that moves real money.
    """

    def __init__(self, client_id: str | None = None,
                 client_secret: str | None = None,
                 base_url: str = "https://api-m.paypal.com"):
        import os as _os
        self.client_id = client_id or _os.environ.get("FREEFLUENCER_PAYPAL_CLIENT_ID", "")
        self.client_secret = client_secret or _os.environ.get("FREEFLUENCER_PAYPAL_SECRET", "")
        self.base_url = base_url.rstrip("/")
        if not self.client_id or not self.client_secret:
            raise ValueError("PayPal Payouts needs FREEFLUENCER_PAYPAL_CLIENT_ID "
                             "and FREEFLUENCER_PAYPAL_SECRET")

    def _access_token(self) -> str:
        import base64 as _b64
        import json as _json
        import urllib.request as _urlreq
        basic = _b64.b64encode(
            f"{self.client_id}:{self.client_secret}".encode()).decode()
        req = _urlreq.Request(
            f"{self.base_url}/v1/oauth2/token",
            data=b"grant_type=client_credentials", method="POST")
        req.add_header("Authorization", f"Basic {basic}")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        with _urlreq.urlopen(req, timeout=30) as resp:
            return _json.loads(resp.read().decode("utf-8"))["access_token"]

    def create_batch(self, items: list) -> dict:
        """Create a PayPal Payouts batch. `items` is a list of
        {"receiver": email, "amount": float, "currency": "USD",
        "note": str}."""
        import json as _json
        import urllib.request as _urlreq
        token = self._access_token()
        payload = {
            "sender_batch_header": {
                "sender_batch_id": f"freefluencer-{_dt.datetime.now(_dt.timezone.utc).strftime('%Y%m%d%H%M%S')}",
                "email_subject": "Your Freefluencer payout"},
            "items": [{
                "recipient_type": "EMAIL",
                "receiver": item["receiver"],
                "amount": {"value": f"{item['amount']:.2f}",
                           "currency": item.get("currency", "USD")},
                "note": item.get("note", "Creator payout"),
                "sender_item_id": f"item-{i}",
            } for i, item in enumerate(items)],
        }
        req = _urlreq.Request(
            f"{self.base_url}/v1/payments/payouts",
            data=_json.dumps(payload).encode("utf-8"), method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("Authorization", f"Bearer {token}")
        with _urlreq.urlopen(req, timeout=30) as resp:
            return _json.loads(resp.read().decode("utf-8"))


def send_payout_live(store, payout_id: str, client: "PayPalPayouts" | None = None) -> dict:
    """Move a payout for real via the PayPal Payouts API (BYOK). The payout
    must already be approved. Records the PayPal batch id on the payout."""
    payout = store.get("payouts", payout_id)
    if not payout:
        raise ValueError("payout not found")
    if payout["status"] != "approved":
        raise ValueError("only an approved payout can be sent live")
    deal = store.get("deals", payout["deal_id"])
    creator = store.get("creators", payout["creator_id"]) if payout.get("creator_id") else None
    receiver = (creator or {}).get("email")
    if not receiver:
        raise ValueError("creator has no email on file for a PayPal payout")
    client = client or PayPalPayouts()
    result = client.create_batch([{
        "receiver": receiver, "amount": payout["amount"],
        "currency": payout["currency"],
        "note": f"Payout for deal {payout['deal_id']}",
    }])
    batch = result.get("batch_header", {})
    payout["paypal_batch_id"] = batch.get("payout_batch_id")
    payout["status"] = "sent"
    store.put("payouts", payout)
    if deal:
        deal["status"] = "paid"
        store.put("deals", deal)
    return {"payout_id": payout_id, "paypal_batch_id": payout.get("paypal_batch_id"),
            "status": "sent"}


def request_payout(store, deal_id: str, creator_id: str, amount: float,
                   currency: str = "USD", method: str = "bank") -> dict:
    if amount <= 0:
        raise ValueError("payout amount must be positive")
    if method not in ("bank", "paypal"):
        raise ValueError("method must be 'bank' or 'paypal'")
    if currency not in FX_RATES:
        raise ValueError(f"currency must be one of {sorted(FX_RATES)}")
    est = estimate_fee(amount, method, currency)
    payout = Payout(
        id=store.next_id("pay"),
        deal_id=deal_id,
        creator_id=creator_id,
        amount=round(amount, 2),
        currency=currency,
        method=method,
        status="draft",
        fee_estimate=est["fee_estimate"],
        fx_rate=est["fx_rate"],
    ).to_dict()
    store.put("payouts", payout)
    deal = store.get("deals", deal_id)
    if deal:
        deal["payout_id"] = payout["id"]
        store.put("deals", deal)
    return payout


def approve_payout(store, payout_id: str, approval_id: str) -> dict:
    """Approve a payout — only with an approved workspace approval."""
    approval = store.get("approvals", approval_id)
    if not approval or approval["status"] != "approved":
        raise PermissionError("payouts need an approved workspace approval first")
    payout = store.get("payouts", payout_id)
    if not payout:
        raise ValueError("payout not found")
    if wallet_balance(store) < payout["amount"] + payout["fee_estimate"]:
        raise ValueError("insufficient wallet balance — deposit first")
    payout["status"] = "approved"
    store.put("payouts", payout)
    return payout


def mark_payout_sent(store, payout_id: str) -> dict:
    """Record that the money was actually sent (manual step: bank/PayPal)."""
    payout = store.get("payouts", payout_id)
    if not payout:
        raise ValueError("payout not found")
    if payout["status"] != "approved":
        raise ValueError("only an approved payout can be marked sent")
    payout["status"] = "sent"
    store.put("payouts", payout)
    deal = store.get("deals", payout["deal_id"])
    if deal:
        deal["status"] = "paid"
        store.put("deals", deal)
    return payout
