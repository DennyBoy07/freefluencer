"""Tests: vetting, briefs/personas, negotiation."""
import pytest

from freefluencer import brief as brief_mod
from freefluencer import sample_data, vetting as vetting_mod
from freefluencer.negotiate import draft_counter, extract_quote
from freefluencer.store import Store


@pytest.fixture()
def store(tmp_path):
    s = Store(str(tmp_path / "store.json"))
    sample_data.seed(s)
    return s


def test_audience_report_shape(store):
    creator = store.all("creators")[0]
    report = vetting_mod.audience_report(store, creator["id"])
    assert report["ok"] is True
    assert report["female_pct"] + report["male_pct"] == 100
    assert len(report["top_countries"]) <= 10


def test_audience_report_unknown_creator(store):
    assert vetting_mod.audience_report(store, "cr-999")["ok"] is False


def test_fake_follower_report_percentages_sum(store):
    creator = next(c for c in store.all("creators")
                   if c["platform"] in ("instagram", "tiktok", "youtube"))
    report = vetting_mod.fake_follower_report(store, creator["id"])
    assert report["ok"] is True
    total = (report["real_pct"] + report["influencer_pct"]
             + report["suspicious_pct"])
    assert abs(total - 100.0) < 0.01


def test_fake_follower_check_not_available_on_x(store):
    creator = next(c for c in store.all("creators") if c["platform"] == "x")
    report = vetting_mod.fake_follower_report(store, creator["id"])
    assert report["ok"] is False
    assert "not available for X" in report["reason"]


def test_views_summary(store):
    creator = store.all("creators")[0]
    summary = vetting_mod.views_summary(creator)
    assert summary["median_views"] <= summary["avg_views"]


def test_brief_from_product_link():
    out = brief_mod.brief_from_product_link(
        "https://example.com/products/smart-chopper-pro")
    assert "smart chopper pro" in out["brief"].lower()
    assert out["link"].startswith("https://")


def test_personas_and_feedback_refine_shortlist(store):
    brief = "US kitchen gadget unboxing creators, 10K-300K followers"
    campaign = brief_mod.create_campaign(store, "Test", brief)
    personas = brief_mod.build_personas(store, campaign["id"], brief)
    assert personas
    assert personas[0]["sample_creator_ids"]
    rejected = personas[0]["sample_creator_ids"][0]
    brief_mod.apply_persona_feedback(store, personas[0]["id"], rejected,
                                     "not a match")
    shortlist = brief_mod.refined_shortlist(store, campaign["id"], brief)
    assert all(r["creator"]["id"] != rejected for r in shortlist)
    with pytest.raises(ValueError):
        brief_mod.apply_persona_feedback(store, personas[0]["id"],
                                         rejected, "maybe")


def test_extract_quote_pulls_fee_and_terms():
    quote = extract_quote(
        "Hi! My rate is $400 for 1 video + 2 stories, 50% upfront, "
        "usage rights for 6 months.")
    assert quote["fee"] == 400.0
    assert "video" in quote["deliverables"]
    assert "usage" in quote["terms"]


def test_extract_quote_no_money():
    quote = extract_quote("Sounds interesting, tell me more!")
    assert quote["fee"] is None
    assert quote["amounts_found"] == []


def test_draft_counter_meets_in_middle():
    creator = {"display_name": "Test Creator", "handle": "test",
               "platform": "instagram", "niche": "tech", "followers": 50000}
    draft = draft_counter(creator, {"fee": 400.0, "deliverables": ["video"],
                                    "terms": {}}, target_price=250.0)
    assert "$250" in draft
    assert "Test Creator" in draft


def test_draft_counter_accepts_when_quote_within_target():
    creator = {"display_name": "Test Creator", "handle": "test",
               "platform": "instagram", "niche": "tech", "followers": 50000}
    draft = draft_counter(creator, {"fee": 200.0, "deliverables": ["video"],
                                    "terms": {}}, target_price=250.0)
    assert "$200" in draft
