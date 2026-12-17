"""Tests: contracts, shipping, content review, tracking, payouts,
credits/team, MCP server, CLI smoke, demo."""
import json

import pytest

from freefluencer import brief as brief_mod
from freefluencer import contracts as contracts_mod
from freefluencer import credits as credits_mod
from freefluencer import demo as demo_mod
from freefluencer import mcp_server as mcp_mod
from freefluencer import payouts as payouts_mod
from freefluencer import sample_data, tracking as tracking_mod
from freefluencer import outreach as outreach_mod
from freefluencer.models import Deal
from freefluencer.store import Store
from freefluencer.__main__ import main as cli_main


@pytest.fixture()
def store(tmp_path):
    s = Store(str(tmp_path / "store.json"))
    sample_data.seed(s)
    return s


def _deal(store, price=300.0):
    campaign = brief_mod.create_campaign(store, "T", "kitchen gadget creators")
    creator = store.all("creators")[0]
    deal = Deal(id=store.next_id("deal"), campaign_id=campaign["id"],
                creator_id=creator["id"], target_price=price,
                agreed_fee=price, deliverables="1 video").to_dict()
    store.put("deals", deal)
    return campaign, creator, deal


def test_contract_generated_and_signed_by_both(store):
    _, creator, deal = _deal(store)
    contract = contracts_mod.generate_contract(store, deal["id"], brand="Acme")
    assert "Acme" in contract["text"]
    assert creator["display_name"] in contract["text"]
    assert "300" in contract["text"]
    assert contract["status"] == "draft"
    contracts_mod.sign_contract(store, contract["id"], "brand")
    assert store.get("contracts", contract["id"])["status"] == "signed_brand"
    contracts_mod.sign_contract(store, contract["id"], "creator")
    assert store.get("contracts", contract["id"])["status"] == "signed_both"
    with pytest.raises(ValueError):
        contracts_mod.sign_contract(store, contract["id"], "lawyer")


def test_contract_editable(store):
    _, _, deal = _deal(store)
    contract = contracts_mod.generate_contract(store, deal["id"])
    edited = contracts_mod.edit_contract(store, contract["id"], "CUSTOM TERMS")
    assert edited["text"] == "CUSTOM TERMS"


def test_shipment_lifecycle(store):
    _, _, deal = _deal(store)
    shipment = contracts_mod.record_shipment(store, deal["id"], tracking="TRK-1")
    assert shipment["status"] == "pending"
    contracts_mod.update_shipment(store, shipment["id"], "shipped")
    assert store.get("shipments", shipment["id"])["status"] == "shipped"
    contracts_mod.update_shipment(store, shipment["id"], "delivered")
    assert store.get("deals", deal["id"])["status"] == "shipped"
    with pytest.raises(ValueError):
        contracts_mod.update_shipment(store, shipment["id"], "lost")


def test_content_review_approval_flow(store):
    _, _, deal = _deal(store)
    script = contracts_mod.request_review(store, deal["id"], stage="script")
    contracts_mod.decide_review(store, script["id"], approve=False,
                                notes="Tighten the hook.")
    assert store.get("reviews", script["id"])["status"] == "changes_requested"
    final = contracts_mod.request_review(store, deal["id"], stage="final")
    contracts_mod.decide_review(store, final["id"], approve=True)
    assert store.get("deals", deal["id"])["status"] == "content_approved"


def test_sentiment_counts():
    result = tracking_mod.sentiment_of([
        "Love this! Just ordered one.",
        "Mine broke after a week, not impressed.",
        "Where did you buy this?",
    ])
    assert result["positive"] == 1
    assert result["negative"] == 1
    assert result["neutral"] == 1
    assert "score" in result and "label" in result


def test_track_post_cap_and_report(store):
    campaign, creator, deal = _deal(store)
    post = tracking_mod.track_post(store, deal["id"], creator["id"],
                                   "https://instagram.com/p/1", views=1000,
                                   likes=100, comments_count=10,
                                   comments=["Love this!"])
    assert post["sentiment"]["positive"] == 1
    report = tracking_mod.campaign_report(store, campaign["id"])
    assert report["total_views"] == 1000
    assert report["posts_tracked"] == 1
    assert report["engagement"] == 11.0


def test_track_post_limit_enforced(store):
    _, creator, deal = _deal(store)
    for i in range(tracking_mod.MAX_TRACKED_POSTS):
        tracking_mod.track_post(store, deal["id"], creator["id"],
                                f"https://x.com/p/{i}")
    with pytest.raises(ValueError):
        tracking_mod.track_post(store, deal["id"], creator["id"],
                                "https://x.com/p/overflow")


def test_payout_ledger_approval_and_balance(store):
    _, creator, deal = _deal(store)
    assert payouts_mod.wallet_balance(store) == 0.0
    payouts_mod.deposit(store, 1000.0)
    assert payouts_mod.wallet_balance(store) == 1000.0
    payout = payouts_mod.request_payout(store, deal["id"], creator["id"],
                                        300.0, currency="USD", method="paypal")
    assert payout["fee_estimate"] > 0  # PayPal takes a percentage
    assert payout["status"] == "draft"
    approval = outreach_mod.request_approval(store, "payout", payout["id"], "pay")
    with pytest.raises(PermissionError):
        payouts_mod.approve_payout(store, payout["id"], approval["id"])
    outreach_mod.approve(store, approval["id"])
    payouts_mod.approve_payout(store, payout["id"], approval["id"])
    assert payouts_mod.wallet_balance(store) < 700.0  # fee included
    payouts_mod.mark_payout_sent(store, payout["id"])
    assert store.get("payouts", payout["id"])["status"] == "sent"
    assert store.get("deals", deal["id"])["status"] == "paid"


def test_payout_insufficient_balance(store):
    _, creator, deal = _deal(store)
    payout = payouts_mod.request_payout(store, deal["id"], creator["id"], 500.0)
    approval = outreach_mod.request_approval(store, "payout", payout["id"], "pay")
    outreach_mod.approve(store, approval["id"])
    with pytest.raises(ValueError, match="insufficient wallet balance"):
        payouts_mod.approve_payout(store, payout["id"], approval["id"])


def test_payout_fee_estimate_currencies(store):
    est = payouts_mod.estimate_fee(100.0, "bank", "EUR")
    assert est["fx_rate"] == 0.92
    assert est["creator_receives"] == 92.0
    _, creator, deal = _deal(store)
    with pytest.raises(ValueError):
        payouts_mod.request_payout(store, deal["id"], creator["id"], 10.0,
                                   currency="XXX")


def test_credits_are_free_by_design(store):
    credits_mod.log_usage(store, "audience_report", units=2)
    credits_mod.log_usage(store, "fake_follower_check", units=1)
    summary = credits_mod.usage_summary(store)
    assert summary["charged_credits"] == 0
    assert summary["would_be_credits"] == 110.0  # 2*40 + 30
    assert summary["actions_logged"] == 2


def test_team_dedup(store):
    campaign, creator, deal = _deal(store)
    other = store.all("creators")[1]
    result = credits_mod.dedup_shortlist(store, campaign["id"],
                                         [creator["id"], other["id"]])
    assert result["kept"] == [other["id"]]
    assert result["dropped_duplicates"] == [creator["id"]]
    member = credits_mod.add_member(store, "Denny", "denny@example.com", "owner")
    assert member["role"] == "owner"
    with pytest.raises(ValueError):
        credits_mod.add_member(store, "X", "x@example.com", "admin")


def test_webhook_failure_recorded_not_raised(store):
    credits_mod.add_webhook(store, "http://127.0.0.1:1/hook", events=["deal.*"])
    results = credits_mod.notify_webhooks(store, "deal.created", {"id": "d-1"})
    assert len(results) == 1
    assert results[0]["ok"] is False


def test_mcp_has_24_tools_and_calls_work(store):
    assert len(mcp_mod.TOOLS) == 24
    server = mcp_mod.McpServer(store)
    init = server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init["result"]["serverInfo"]["name"] == "freefluencer"
    listed = server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert len(listed["result"]["tools"]) == 24
    called = server.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                            "params": {"name": "search_creators",
                                       "arguments": {"brief": "fitness creators"}}})
    payload = json.loads(called["result"]["content"][0]["text"])
    assert payload["results"]
    bad = server.handle({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                         "params": {"name": "nope", "arguments": {}}})
    assert "error" in bad


def test_cli_doctor_seed_search(tmp_path, capsys):
    path = str(tmp_path / "store.json")
    assert cli_main(["--store", path, "seed"]) == 0
    assert cli_main(["--store", path, "doctor"]) == 0
    out = capsys.readouterr().out
    assert "60" in out
    assert cli_main(["--store", path, "search", "fitness creators",
                     "--limit", "3"]) == 0


def test_demo_runs_offline_end_to_end(tmp_path, capsys):
    store = Store(str(tmp_path / "store.json"))
    result = demo_mod.run_demo(store, verbose=False)
    assert result["campaign"]["status"] == "done"
    assert result["deal"]["status"] == "done"
    assert result["report"]["total_views"] == 48200
    assert result["usage"]["charged_credits"] == 0
    assert result["emails_sent_mock"] == 1 + result["bulk_sent"]
    assert result["bulk_sent"] >= 1
    assert store.get("campaigns", result["campaign"]["id"])["status"] == "done"
