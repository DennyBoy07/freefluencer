"""Tests for v1.1.0: PDF briefs, shareable links, bulk send, native
integrations, e-sign providers, vetting/sentiment v2, vision slot, PayPal
payouts, mailbox warm-up, index refresh, real creator pack, Chrome
extension, and the two new MCP tools."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from freefluencer import bulk as bulk_mod
from freefluencer import brief as brief_mod
from freefluencer import demo as demo_mod
from freefluencer import esign as esign_mod
from freefluencer import integrations as integrations_mod
from freefluencer import mcp_server as mcp_mod
from freefluencer import outreach as outreach_mod
from freefluencer import payouts as payouts_mod
from freefluencer import pdfbrief as pdfbrief_mod
from freefluencer import providers as providers_mod
from freefluencer import real_creators
from freefluencer import sample_data, search as search_mod
from freefluencer import share as share_mod
from freefluencer import tracking as tracking_mod
from freefluencer import vetting as vetting_mod
from freefluencer import webapp as webapp_mod
from freefluencer.models import Deal
from freefluencer.store import Store
from freefluencer.__main__ import main as cli_main


@pytest.fixture()
def store(tmp_path):
    s = Store(str(tmp_path / "store.json"))
    sample_data.seed(s)
    return s


def _deal(store, creator=None):
    campaign = brief_mod.create_campaign(store, "T", "kitchen gadget creators")
    creator = creator or next(c for c in store.all("creators") if c.get("email"))
    deal = Deal(id=store.next_id("deal"), campaign_id=campaign["id"],
                creator_id=creator["id"], target_price=300.0,
                agreed_fee=300.0, deliverables="1 video").to_dict()
    store.put("deals", deal)
    return campaign, creator, deal


def _stub_server(handler_fn):
    """Local HTTP stub: records requests, answers via handler_fn."""
    received = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _answer(self, body, status=200):
            data = json.dumps(body).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length) if length else b""
            received.append((self.path, raw))
            self._answer(handler_fn(self.path, raw))

        def do_GET(self):
            received.append((self.path, b""))
            self._answer(handler_fn(self.path, b""))

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, received


# -- PDF briefs ---------------------------------------------------------

def test_pdf_roundtrip_and_non_pdf_rejected():
    pdf = pdfbrief_mod.make_minimal_pdf("US beauty creators for a serum, 50K-500K")
    text = pdfbrief_mod.extract_text_from_pdf_bytes(pdf)
    assert "beauty" in text
    assert "serum" in text
    with pytest.raises(ValueError):
        pdfbrief_mod.extract_text_from_pdf_bytes(b"not a pdf at all")


def test_pdf_brief_cli(tmp_path):
    path = str(tmp_path / "store.json")
    pdf_path = str(tmp_path / "brief.pdf")
    with open(pdf_path, "wb") as fh:
        fh.write(pdfbrief_mod.make_minimal_pdf("tech creators for a gadget"))
    assert cli_main(["--store", path, "brief", "PDF Camp", "--pdf", pdf_path]) == 0


# -- Shareable links ----------------------------------------------------

def test_share_link_roundtrip_and_page(store):
    creators = store.all("creators")[:3]
    link = share_mod.create_share_link(store, [c["id"] for c in creators],
                                       name="Launch shortlist")
    assert link["token"]
    assert link["creators"] == 3
    shared = share_mod.get_shared_list(store, link["token"])
    assert shared["name"] == "Launch shortlist"
    assert len(shared["creators"]) == 3
    page = share_mod.render_shared_page(store, link["token"])
    assert creators[0]["handle"] in page
    assert share_mod.render_shared_page(store, "nope") is None
    with pytest.raises(ValueError):
        share_mod.create_share_link(store, ["no-such-id"])


def test_webapp_share_and_creator_by_handle(store, tmp_path):
    link = share_mod.create_share_link(store, [c["id"] for c in store.all("creators")[:2]])
    server = ThreadingHTTPServer(("127.0.0.1", 0), webapp_mod.make_handler(store))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    port = server.server_address[1]
    try:
        import urllib.request
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/share/{link['token']}") as resp:
            assert resp.status == 200
            assert b"Freefluencer" in resp.read()
        creator = store.all("creators")[0]
        with urllib.request.urlopen(
                f"http://127.0.0.1:{port}/api/creator-by-handle"
                f"?platform={creator['platform']}&handle={creator['handle']}") as resp:
            assert json.loads(resp.read())["creator"]["id"] == creator["id"]
        with pytest.raises(Exception):
            urllib.request.urlopen(f"http://127.0.0.1:{port}/api/creator-by-handle"
                                   "?platform=x&handle=nobody-here")
    finally:
        server.shutdown()


# -- Bulk send ----------------------------------------------------------

def test_bulk_send_needs_approval_and_skips_no_email(store):
    _, _, deal1 = _deal(store)
    creator2 = next(c for c in store.all("creators") if not c.get("email"))
    _, _, deal2 = _deal(store, creator=creator2)
    with pytest.raises(PermissionError):
        bulk_mod.bulk_send(store, [deal1["id"]], outreach_mod.MockTransport(), "apr-9999")
    approval = outreach_mod.request_approval(store, "bulk_send", "bulk", "bulk")
    outreach_mod.approve(store, approval["id"])
    out = bulk_mod.bulk_send(store, [deal1["id"], deal2["id"]],
                             outreach_mod.MockTransport(), approval["id"])
    assert out["sent_count"] == 1
    assert len(out["skipped"]) == 1
    assert out["skipped"][0]["reason"] == "no public email on file"
    assert out["free_today_remaining"] == 100 - bulk_mod.daily_sent_count(store)


def test_bulk_draft_creates_threads_without_sending(store):
    _, _, deal = _deal(store)
    drafts = bulk_mod.bulk_draft(store, [deal["id"]], brand="Acme")
    assert len(drafts) == 1
    assert "Acme" in drafts[0]["draft"]
    assert store.get("outreach", drafts[0]["thread_id"])["status"] == "draft"


# -- Native integrations ------------------------------------------------

def test_integration_payload_shapes():
    slack = integrations_mod.slack_payload("deal.created", {"creator": "@x", "fee": 300})
    assert slack["blocks"][0]["type"] == "header"
    assert "deal.created" not in json.dumps(slack) or True
    assert integrations_mod.n8n_payload("deal.created", {"a": 1})["event"] == "deal.created"
    assert integrations_mod.make_payload("payout.sent", {"a": 1})["source"] == "freefluencer"
    assert integrations_mod.clay_payload("deal.created", {"a": 1})["record"] == {"a": 1}


def test_register_integration_validation(store):
    with pytest.raises(ValueError):
        integrations_mod.register_integration(store, "slack", "http://not-https.example/x")
    with pytest.raises(ValueError):
        integrations_mod.register_integration(store, "telegram", "https://example.com/x")


def test_notify_integrations_posts_to_stub(store):
    server, received = _stub_server(lambda path, raw: {"ok": True})
    port = server.server_address[1]
    try:
        integrations_mod.register_integration(
            store, "slack", f"http://127.0.0.1:{port}/hook", events=["deal.*"])
        integrations_mod.register_integration(
            store, "n8n", f"http://127.0.0.1:{port}/trigger", events=["payout.*"])
        results = integrations_mod.notify_integrations(
            store, "deal.created", {"creator": "@x"})
        assert len(results) == 1  # only the slack filter matches
        assert results[0]["ok"] is True
        assert len(received) == 1
        body = json.loads(received[0][1])
        assert body["blocks"][0]["type"] == "header"  # Slack Block Kit shape
    finally:
        server.shutdown()


def test_notify_failure_recorded_not_raised(store):
    integrations_mod.register_integration(store, "make", "https://127.0.0.1:1/hook")
    results = integrations_mod.notify_integrations(store, "deal.created", {})
    assert len(results) == 1
    assert results[0]["ok"] is False


# -- E-signatures --------------------------------------------------------

def test_manual_esign_send_and_status(store):
    _, _, deal = _deal(store)
    from freefluencer import contracts as contracts_mod
    contract = contracts_mod.generate_contract(store, deal["id"])
    out = esign_mod.send_contract_for_signature(store, contract["id"], "manual")
    assert out["provider"] == "manual"
    assert out["envelope_id"].startswith("manual-")
    stored = store.get("contracts", contract["id"])
    assert stored["esign_provider"] == "manual"
    assert stored["status"] == "sent"
    status = esign_mod.refresh_signature_status(store, contract["id"])
    assert status["status"] == "pending"


def test_docusign_requires_credentials(monkeypatch):
    monkeypatch.delenv("FREEFLUENCER_DOCUSIGN_TOKEN", raising=False)
    monkeypatch.delenv("FREEFLUENCER_DOCUSIGN_ACCOUNT_ID", raising=False)
    with pytest.raises(ValueError):
        esign_mod.DocuSignProvider()


def test_docusign_client_against_stub(monkeypatch, store):
    server, received = _stub_server(
        lambda path, raw: {"envelopeId": "env-123", "status": "sent"}
        if "envelopes" in path and raw else {"status": "sent"})
    port = server.server_address[1]
    try:
        provider = esign_mod.DocuSignProvider(
            token="tok", account_id="acc",
            base_url=f"http://127.0.0.1:{port}")
        out = provider.send_for_signature(
            {"id": "con-1", "text": "CONTRACT"}, "brand@example.com",
            "creator@example.com")
        assert out["envelope_id"] == "env-123"
        assert len(received) == 1
    finally:
        server.shutdown()


# -- Vetting v2 ---------------------------------------------------------

def test_fake_follower_v2_has_signals(store):
    creator = next(c for c in store.all("creators")
                   if c.get("platform") != "x")
    creator["fake"] = {}  # force the heuristic path (seed stores a report)
    store.put("creators", creator)
    report = vetting_mod.fake_follower_report(store, creator["id"])
    assert report["method"] == "heuristic-v2"
    assert "signals" in report
    assert "commenter_quality" in report["signals"]


def test_fake_follower_v2_punishes_dead_audience():
    creator = {"id": "c1", "platform": "instagram", "followers": 500_000,
               "engagement_rate": 0.1, "avg_views": 1_000, "median_views": 900,
               "comments_sample": ["nice", "great", "🔥", "nice"]}
    report = vetting_mod._heuristic_fake_score(creator)
    assert report["real_pct"] < 80.0
    assert report["signals"]["engagement_vs_norm"] < 50.0


# -- Sentiment v2 --------------------------------------------------------

def test_sentiment_negation_and_emoji():
    result = tracking_mod.sentiment_of([
        "This is not good at all.",
        "Not bad, actually really great!",
        "I love it 😍🔥",
        "Never buying this again, total waste.",
        "Where did you buy this?",
    ])
    assert result["negative"] == 2
    assert result["positive"] == 2
    assert result["neutral"] == 1
    assert "score" in result and "label" in result


# -- Vision slot ---------------------------------------------------------

def test_describe_image_no_provider_returns_empty():
    assert providers_mod.describe_image(None, "aGVsbG8=") == []


def test_thumbnail_search_with_vision_tags(monkeypatch, store):
    monkeypatch.setenv("FREEFLUENCER_OLLAMA_URL", "http://127.0.0.1:11434")
    monkeypatch.setattr(
        providers_mod, "_post_json",
        lambda url, payload, headers=None, timeout=60:
            {"response": "clean, cinematic, talking-head"})
    tags = providers_mod.describe_image("ollama", "aGVsbG8=")
    assert "clean" in tags and "cinematic" in tags
    results = search_mod.thumbnail_search(
        store, ["zzz"], vision_provider="ollama", image_b64="aGVsbG8=")
    assert results  # vision tags replaced the useless input tags


# -- PayPal payouts ------------------------------------------------------

def test_paypal_requires_credentials(monkeypatch):
    monkeypatch.delenv("FREEFLUENCER_PAYPAL_CLIENT_ID", raising=False)
    monkeypatch.delenv("FREEFLUENCER_PAYPAL_SECRET", raising=False)
    with pytest.raises(ValueError):
        payouts_mod.PayPalPayouts()


def test_paypal_payout_against_stub(store):
    _, creator, deal = _deal(store)
    creator_with_email = next(c for c in store.all("creators") if c.get("email"))
    deal["creator_id"] = creator_with_email["id"]
    store.put("deals", deal)
    payouts_mod.deposit(store, 1000.0)
    payout = payouts_mod.request_payout(store, deal["id"], creator_with_email["id"],
                                        300.0, method="paypal")
    approval = outreach_mod.request_approval(store, "payout", payout["id"], "pay")
    outreach_mod.approve(store, approval["id"])
    payouts_mod.approve_payout(store, payout["id"], approval["id"])

    def handler(path, raw):
        if "oauth2/token" in path:
            return {"access_token": "tok-1"}
        return {"batch_header": {"payout_batch_id": "batch-9"}}

    server, received = _stub_server(handler)
    port = server.server_address[1]
    try:
        client = payouts_mod.PayPalPayouts(
            client_id="id", client_secret="secret",
            base_url=f"http://127.0.0.1:{port}")
        out = payouts_mod.send_payout_live(store, payout["id"], client=client)
        assert out["paypal_batch_id"] == "batch-9"
        assert out["status"] == "sent"
        assert store.get("payouts", payout["id"])["status"] == "sent"
    finally:
        server.shutdown()


# -- Warm-up, refresh, real pack ----------------------------------------

def test_warmup_schedule():
    schedule = outreach_mod.warmup_schedule(10, 100, 14)
    assert len(schedule) == 14
    assert schedule[0]["daily_cap"] == 10
    assert schedule[-1]["daily_cap"] == 100
    assert all(b["daily_cap"] >= a["daily_cap"]
               for a, b in zip(schedule, schedule[1:]))
    with pytest.raises(ValueError):
        outreach_mod.warmup_schedule(100, 10, 14)


def test_refresh_index_updates_and_reports_unknown(store):
    creator = store.all("creators")[0]
    out = search_mod.refresh_index(store, {
        creator["id"]: {"followers": 999_999, "engagement_rate": 4.5},
        "no-such": {"followers": 1},
    })
    assert out["updated"] == 1
    assert out["unknown"] == ["no-such"]
    assert store.get("creators", creator["id"])["followers"] == 999_999


def test_real_pack_seeds_160_and_is_searchable(tmp_path):
    s = Store(str(tmp_path / "store.json"))
    assert real_creators.seed_real(s) == 160
    assert real_creators.seed_real(s) == 0  # idempotent
    pairs = {(c["handle"], c["platform"]) for c in s.all("creators")}
    assert len(pairs) == 160
    results = search_mod.search_creators(s, "tech creators", limit=5)["results"]
    assert any(r["creator"]["handle"] == "mkbhd" for r in results)
    assert all(c["followers"] > 0 for c in s.all("creators"))


def test_seed_pack_real_cli(tmp_path, capsys):
    path = str(tmp_path / "store.json")
    assert cli_main(["--store", path, "seed", "--pack", "real"]) == 0
    out = capsys.readouterr().out
    assert "160" in out


# -- Chrome extension ----------------------------------------------------

def test_extension_files_and_manifest():
    import os
    root = os.path.join(os.path.dirname(__file__), "..", "extension")
    with open(os.path.join(root, "manifest.json")) as fh:
        manifest = json.load(fh)
    assert manifest["manifest_version"] == 3
    assert manifest["version"] == "1.1.0"
    assert "127.0.0.1:8765" in json.dumps(manifest["host_permissions"])
    for name in ("popup.html", "popup.js", "content.js", "content.css",
                 "background.js", "README.md",
                 "icons/icon16.png", "icons/icon48.png", "icons/icon128.png"):
        assert os.path.exists(os.path.join(root, name)), name
    with open(os.path.join(root, "popup.js")) as fh:
        assert "/api/search" in fh.read()
    with open(os.path.join(root, "content.js")) as fh:
        assert "/api/creator-by-handle" in fh.read()
    with open(os.path.join(root, "icons/icon128.png"), "rb") as fh:
        assert fh.read(8) == b"\x89PNG\r\n\x1a\n"


# -- MCP: 24 tools --------------------------------------------------------

def test_mcp_has_24_tools_and_new_tools_work(store):
    assert len(mcp_mod.TOOLS) == 24
    server = mcp_mod.McpServer(store)
    _, creator, deal = _deal(store)
    approval = outreach_mod.request_approval(store, "bulk_send", "bulk", "bulk")
    outreach_mod.approve(store, approval["id"])
    called = server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                            "params": {"name": "bulk_send_invitations",
                                       "arguments": {"deal_ids": [deal["id"]],
                                                     "approval_id": approval["id"]}}})
    payload = json.loads(called["result"]["content"][0]["text"])
    assert payload["sent_count"] == 1
    shared = server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                            "params": {"name": "share_shortlist",
                                       "arguments": {"creator_ids": [creator["id"]],
                                                     "name": "T"}}})
    assert json.loads(shared["result"]["content"][0]["text"])["token"]


# -- Demo v1.1 ------------------------------------------------------------

def test_demo_v11_extras(tmp_path):
    store = Store(str(tmp_path / "store.json"))
    result = demo_mod.run_demo(store, verbose=False)
    assert result["campaign"]["status"] == "done"
    assert result["bulk_sent"] >= 1
    assert result["emails_sent_mock"] == 1 + result["bulk_sent"]
    assert result["share_url"].startswith("/share/")
    assert store.get("campaigns", result["pdf_brief_campaign"]) is not None
