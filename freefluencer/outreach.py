"""Freefluencer — outreach: drafting, approval-gated sending, follow-ups.

Nothing is ever sent without an approval — the same rule Keepword uses.
The default transport is a mock (records the email, sends nothing); plug in
real SMTP with your own mailbox config to actually send.
"""
from __future__ import annotations

import datetime as _dt
import smtplib
from email.message import EmailMessage

from .models import Approval, Outreach
from .providers import generate_or_template

# Creator local working hours and a small public-holiday list per country.
# Follow-ups are only due inside 09:00–17:00 creator-local time and never on
# a listed local holiday.
BUSINESS_HOURS = (9, 17)
HOLIDAYS = {
    "US": {"2026-12-25", "2027-01-01", "2026-07-04"},
    "GB": {"2026-12-25", "2027-01-01"},
    "IN": {"2026-12-25", "2027-01-01", "2026-11-08"},
    "DE": {"2026-12-25", "2027-01-01"},
    "BR": {"2026-12-25", "2027-01-01"},
    "JP": {"2026-12-25", "2027-01-01"},
    "KR": {"2026-12-25", "2027-01-01"},
    "AU": {"2026-12-25", "2027-01-01"},
    "CA": {"2026-12-25", "2027-01-01"},
    "FR": {"2026-12-25", "2027-01-01"},
}
# UTC offsets (standard time) for the seeded countries.
UTC_OFFSETS = {"US": -5, "GB": 0, "IN": 5, "DE": 1, "BR": -3, "JP": 9,
               "KR": 9, "AU": 10, "CA": -5, "FR": 1}

MAX_FOLLOWUPS = 2          # after 2 unanswered follow-ups, #3 waits for review
DAILY_FREE_EMAILS = 100    # original's free daily allowance
DAILY_CAP_PER_MAILBOX = 2500
WARMUP_DAYS = 14           # mailbox warm-up ramp, like the original's pre-warmed mailbox


def warmup_schedule(start_daily: int = 10, target_daily: int = 100,
                    days: int = WARMUP_DAYS) -> list:
    """Mailbox warm-up ramp: start low and raise the daily send cap each
    day, so a new mailbox builds sender reputation instead of tripping spam
    filters. This is the free equivalent of the original's pre-warmed
    mailbox — your own mailbox, warmed up by a schedule instead of a fee."""
    if start_daily < 1 or target_daily < start_daily or days < 1:
        raise ValueError("warm-up needs 1 <= start <= target and days >= 1")
    schedule = []
    for day in range(1, days + 1):
        cap = round(start_daily + (target_daily - start_daily) * (day - 1) / max(1, days - 1))
        schedule.append({"day": day, "daily_cap": cap})
    return schedule


def draft_invitation(creator: dict, campaign: dict, brand: str = "your brand",
                     offer: str = "", provider: str | None = None) -> str:
    """Personalised first email: a per-creator opener built from their niche
    and recent post titles, then the offer. BYOK LLM makes it smarter; the
    template works offline."""
    niche = creator.get("niche", "content")
    posts = creator.get("posts", [])
    recent = posts[0]["title"] if posts else f"your {niche} content"
    template = (
        f"Hi {creator.get('display_name', creator.get('handle'))},\n\n"
        f"I found your {niche} content — especially \"{recent}\" — and it is "
        f"exactly the kind of honest, native-feeling work we look for.\n\n"
        f"I'm {brand}. We would love to send you our product to try and, if "
        f"you like it, feature it in a video. {offer}\n\n"
        f"Would you be open to a quick chat about rates and timing?\n\n"
        f"Best,\n{brand}"
    )
    prompt = (
        f"Write a short, warm, personalised influencer outreach email to "
        f"{creator.get('display_name')} ({creator.get('handle')}, "
        f"{creator.get('platform')}, {niche} niche, "
        f"{creator.get('followers', 0):,} followers). Mention their post "
        f"\"{recent}\". Brand: {brand}. Offer: {offer or 'product gifting'}."
    )
    return generate_or_template(provider, prompt, template)


def request_approval(store, kind: str, ref_id: str, summary: str) -> dict:
    approval = Approval(
        id=store.next_id("apr"),
        kind=kind,
        ref_id=ref_id,
        summary=summary,
        status="pending",
        created=_dt.datetime.now(_dt.timezone.utc).isoformat(),
    ).to_dict()
    store.put("approvals", approval)
    return approval


def approve(store, approval_id: str) -> dict:
    approval = store.get("approvals", approval_id)
    if not approval:
        raise ValueError("approval not found")
    approval["status"] = "approved"
    approval["decided"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    store.put("approvals", approval)
    return approval


def reject(store, approval_id: str) -> dict:
    approval = store.get("approvals", approval_id)
    if not approval:
        raise ValueError("approval not found")
    approval["status"] = "rejected"
    approval["decided"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    store.put("approvals", approval)
    return approval


def pending_approvals(store, kind: str | None = None) -> list:
    rows = store.find("approvals", status="pending")
    if kind:
        rows = [r for r in rows if r["kind"] == kind]
    return rows


class MailTransport:
    """Pluggable mail transport. MockTransport records, SMTPTransport sends."""

    def send(self, to: str, subject: str, body: str) -> dict:
        raise NotImplementedError


class MockTransport(MailTransport):
    def __init__(self):
        self.sent: list = []

    def send(self, to: str, subject: str, body: str) -> dict:
        record = {"to": to, "subject": subject, "body": body,
                  "at": _dt.datetime.now(_dt.timezone.utc).isoformat(),
                  "transport": "mock"}
        self.sent.append(record)
        return {"ok": True, "transport": "mock", "record": record}


class SmtpTransport(MailTransport):
    """Your own mailbox: host, port, user, password, from address."""

    def __init__(self, host: str, port: int, user: str, password: str,
                 from_addr: str, use_tls: bool = True):
        self.host, self.port, self.user = host, port, user
        self.password, self.from_addr, self.use_tls = password, from_addr, use_tls

    def send(self, to: str, subject: str, body: str) -> dict:
        msg = EmailMessage()
        msg["From"] = self.from_addr
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)
        if self.use_tls:
            server = smtplib.SMTP(self.host, self.port)
            server.starttls()
        else:
            server = smtplib.SMTP_SSL(self.host, self.port)
        try:
            server.login(self.user, self.password)
            server.send_message(msg)
        finally:
            server.quit()
        return {"ok": True, "transport": "smtp"}


def start_outreach(store, deal_id: str, creator: dict, campaign: dict,
                   brand: str = "your brand", offer: str = "",
                   provider: str | None = None) -> dict:
    """Create an outreach thread with a drafted invitation (not sent)."""
    thread = Outreach(
        id=store.next_id("out"),
        deal_id=deal_id,
        creator_id=creator["id"],
        status="draft",
    ).to_dict()
    text = draft_invitation(creator, campaign, brand=brand, offer=offer,
                            provider=provider)
    thread["history"] = [{"kind": "draft", "text": text,
                          "at": _dt.datetime.now(_dt.timezone.utc).isoformat()}]
    store.put("outreach", thread)
    return thread


def send_invitation(store, thread_id: str, transport: MailTransport,
                    approval_id: str) -> dict:
    """Send the drafted invitation — only with an approved approval."""
    approval = store.get("approvals", approval_id)
    if not approval or approval["status"] != "approved":
        raise PermissionError("sending needs an approved approval first")
    thread = store.get("outreach", thread_id)
    if not thread:
        raise ValueError("outreach thread not found")
    deal = store.get("deals", thread["deal_id"])
    creator = store.get("creators", thread["creator_id"])
    if not creator or not creator.get("email"):
        raise ValueError("creator has no public email on file")
    draft = thread["history"][-1]["text"] if thread["history"] else ""
    subject = f"Collaboration invitation for {creator.get('display_name')}"
    result = transport.send(creator["email"], subject, draft)
    thread["status"] = "sent"
    thread["last_sent"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    thread["history"].append({"kind": "sent", "text": draft,
                              "at": thread["last_sent"]})
    store.put("outreach", thread)
    if deal:
        deal["status"] = "contacted"
        store.put("deals", deal)
    return {"ok": True, "thread": thread, "transport": result}


def record_reply(store, thread_id: str, reply_text: str,
                 reply_kind: str = "reply") -> dict:
    """Record a creator reply. 'decline' or 'unsubscribe' stops follow-ups."""
    thread = store.get("outreach", thread_id)
    if not thread:
        raise ValueError("outreach thread not found")
    thread["history"].append({"kind": reply_kind, "text": reply_text,
                              "at": _dt.datetime.now(_dt.timezone.utc).isoformat()})
    if reply_kind == "decline":
        thread["status"] = "declined"
    elif reply_kind == "unsubscribe":
        thread["status"] = "unsubscribed"
    else:
        thread["status"] = "replied"
    store.put("outreach", thread)
    deal = store.get("deals", thread["deal_id"])
    if deal:
        deal["status"] = "replied" if reply_kind == "reply" else reply_kind
        store.put("deals", deal)
    return thread


def _creator_local_now(country: str) -> _dt.datetime:
    offset = UTC_OFFSETS.get(country, 0)
    return _dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(hours=offset)


def followup_due(store, thread_id: str,
                 now: _dt.datetime | None = None) -> dict:
    """Is a follow-up due, and is it inside the creator's working hours and
    not a local holiday? Follow-up #3 needs a review approval first."""
    thread = store.get("outreach", thread_id)
    if not thread:
        raise ValueError("outreach thread not found")
    if thread["status"] in ("replied", "declined", "unsubscribed", "stopped"):
        return {"due": False, "reason": f"thread is {thread['status']}"}
    creator = store.get("creators", thread["creator_id"])
    country = (creator or {}).get("country", "US")
    local = _creator_local_now(country) if now is None else now
    if local.date().isoformat() in HOLIDAYS.get(country, set()):
        return {"due": False, "reason": "local holiday for the creator"}
    if not (BUSINESS_HOURS[0] <= local.hour < BUSINESS_HOURS[1]):
        return {"due": False, "reason": "outside creator working hours (09:00-17:00 local)"}
    next_no = thread["followups_sent"] + 1
    if next_no > MAX_FOLLOWUPS:
        pending = [a for a in pending_approvals(store, "followup3")
                   if a["ref_id"] == thread_id]
        approved = [a for a in store.find("approvals", kind="followup3")
                    if a["ref_id"] == thread_id and a["status"] == "approved"]
        if not approved:
            return {"due": False, "reason": "follow-up 3 needs your review first",
                    "needs_approval": True, "pending": pending}
    return {"due": True, "followup_no": next_no}


def send_followup(store, thread_id: str, transport: MailTransport,
                  approval_id: str | None = None) -> dict:
    """Send the next follow-up. Follow-up #3 needs an approved review."""
    check = followup_due(store, thread_id)
    if not check["due"]:
        if check.get("needs_approval") and approval_id:
            approval = store.get("approvals", approval_id)
            if not approval or approval["status"] != "approved":
                raise PermissionError("follow-up 3 needs an approved review first")
        else:
            raise ValueError(f"follow-up not due: {check.get('reason')}")
    thread = store.get("outreach", thread_id)
    creator = store.get("creators", thread["creator_id"])
    n = thread["followups_sent"] + 1
    text = (f"Hi {creator.get('display_name')},\n\nJust following up on my "
            f"invitation below — would love to hear if you are open to it.\n\n"
            f"Best regards")
    result = transport.send(creator["email"], "Re: Collaboration invitation",
                            text)
    thread["followups_sent"] = n
    thread["last_sent"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    thread["history"].append({"kind": f"followup-{n}", "text": text,
                              "at": thread["last_sent"]})
    store.put("outreach", thread)
    return {"ok": True, "followup_no": n, "thread": thread,
            "transport": result}
