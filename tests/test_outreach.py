"""Tests: outreach approval gate, sending, follow-up rules."""
import datetime as dt

import pytest

from freefluencer import brief as brief_mod
from freefluencer import outreach as outreach_mod
from freefluencer import sample_data
from freefluencer.models import Deal
from freefluencer.store import Store


@pytest.fixture()
def store(tmp_path):
    s = Store(str(tmp_path / "store.json"))
    sample_data.seed(s)
    return s


@pytest.fixture()
def setup(tmp_path):
    s = Store(str(tmp_path / "store.json"))
    sample_data.seed(s)
    campaign = brief_mod.create_campaign(s, "Test", "kitchen gadget creators")
    creator = next(c for c in s.all("creators") if c.get("email")
                   and c["niche"] == "kitchen gadgets")
    deal = Deal(id=s.next_id("deal"), campaign_id=campaign["id"],
                creator_id=creator["id"], target_price=200.0).to_dict()
    s.put("deals", deal)
    thread = outreach_mod.start_outreach(s, deal["id"], creator, campaign,
                                         brand="Acme")
    return s, campaign, creator, deal, thread


def test_draft_contains_personalised_opener(setup):
    _, _, creator, _, thread = setup
    text = thread["history"][0]["text"]
    assert creator["display_name"] in text
    assert "kitchen" in text.lower()


def test_send_without_approval_is_blocked(setup):
    store, _, _, _, thread = setup
    approval = outreach_mod.request_approval(store, "send", thread["id"], "send it")
    with pytest.raises(PermissionError):
        outreach_mod.send_invitation(store, thread["id"],
                                     outreach_mod.MockTransport(), approval["id"])


def test_send_with_approval_works_and_updates_deal(setup):
    store, _, creator, deal, thread = setup
    approval = outreach_mod.request_approval(store, "send", thread["id"], "send it")
    outreach_mod.approve(store, approval["id"])
    transport = outreach_mod.MockTransport()
    out = outreach_mod.send_invitation(store, thread["id"], transport, approval["id"])
    assert out["ok"] is True
    assert out["thread"]["status"] == "sent"
    assert len(transport.sent) == 1
    assert transport.sent[0]["to"] == creator["email"]
    assert store.get("deals", deal["id"])["status"] == "contacted"


def test_send_fails_when_creator_has_no_email(store):
    campaign = brief_mod.create_campaign(store, "T", "fitness creators")
    creator = next(c for c in store.all("creators") if not c.get("email"))
    deal = Deal(id=store.next_id("deal"), campaign_id=campaign["id"],
                creator_id=creator["id"]).to_dict()
    store.put("deals", deal)
    thread = outreach_mod.start_outreach(store, deal["id"], creator, campaign)
    approval = outreach_mod.request_approval(store, "send", thread["id"], "x")
    outreach_mod.approve(store, approval["id"])
    with pytest.raises(ValueError, match="no public email"):
        outreach_mod.send_invitation(store, thread["id"],
                                     outreach_mod.MockTransport(), approval["id"])


def test_reply_stops_followups(setup):
    store, _, _, _, thread = setup
    outreach_mod.record_reply(store, thread["id"], "No thanks.", "decline")
    assert store.get("outreach", thread["id"])["status"] == "declined"
    check = outreach_mod.followup_due(store, thread["id"])
    assert check["due"] is False


def test_unsubscribe_stops_followups(setup):
    store, _, _, _, thread = setup
    outreach_mod.record_reply(store, thread["id"], "Remove me.", "unsubscribe")
    assert outreach_mod.followup_due(store, thread["id"])["due"] is False


def _working_hours_now(country="US"):
    # 14:00 UTC = 09:00 US Eastern — inside working hours, not a holiday.
    return dt.datetime(2026, 12, 18, 14, 0, tzinfo=dt.timezone.utc)


def test_followup_due_inside_working_hours(setup):
    store, _, _, _, thread = setup
    thread["status"] = "sent"
    store.put("outreach", thread)
    check = outreach_mod.followup_due(store, thread["id"], now=_working_hours_now())
    assert check["due"] is True
    assert check["followup_no"] == 1


def test_followup_not_due_outside_working_hours(setup):
    store, _, _, _, thread = setup
    thread["status"] = "sent"
    store.put("outreach", thread)
    # 03:00 UTC = 22:00 US Eastern — outside working hours.
    night = dt.datetime(2026, 12, 18, 3, 0, tzinfo=dt.timezone.utc)
    check = outreach_mod.followup_due(store, thread["id"], now=night)
    assert check["due"] is False
    assert "working hours" in check["reason"]


def test_followup_not_due_on_local_holiday(setup):
    store, _, _, _, thread = setup
    thread["status"] = "sent"
    store.put("outreach", thread)
    # Christmas Day 2026, 14:00 UTC — a US holiday.
    holiday = dt.datetime(2026, 12, 25, 14, 0, tzinfo=dt.timezone.utc)
    check = outreach_mod.followup_due(store, thread["id"], now=holiday)
    assert check["due"] is False
    assert "holiday" in check["reason"]


def test_third_followup_needs_review(setup):
    store, _, _, _, thread = setup
    thread["status"] = "sent"
    thread["followups_sent"] = 2
    store.put("outreach", thread)
    check = outreach_mod.followup_due(store, thread["id"], now=_working_hours_now())
    assert check["due"] is False
    assert check["needs_approval"] is True
    # Request + approve the review, then it becomes due.
    approval = outreach_mod.request_approval(store, "followup3", thread["id"],
                                             "review follow-up 3")
    outreach_mod.approve(store, approval["id"])
    check = outreach_mod.followup_due(store, thread["id"], now=_working_hours_now())
    assert check["due"] is True
    assert check["followup_no"] == 3


def test_send_followup_records_history(setup):
    store, _, _, _, thread = setup
    thread["status"] = "sent"
    store.put("outreach", thread)
    # Force the due check by monkeypatching the local-now helper via a
    # working-hours timestamp passed through send_followup is not possible,
    # so call followup_due's logic through a direct send with a stubbed clock:
    import freefluencer.outreach as om
    real = om._creator_local_now
    om._creator_local_now = lambda country: dt.datetime(
        2026, 12, 18, 14, 0, tzinfo=dt.timezone.utc)
    try:
        out = om.send_followup(store, thread["id"], om.MockTransport())
    finally:
        om._creator_local_now = real
    assert out["followup_no"] == 1
    assert store.get("outreach", thread["id"])["followups_sent"] == 1
