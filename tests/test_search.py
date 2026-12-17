"""Tests: creator discovery — brief parsing, search, lookalike, keyword,
hashtag, thumbnail, competitor, email lookup, import/export."""
import pytest

from freefluencer import sample_data, search as search_mod
from freefluencer.store import Store


@pytest.fixture()
def store(tmp_path):
    s = Store(str(tmp_path / "store.json"))
    assert sample_data.seed(s) == 60
    return s


def test_parse_brief_extracts_niche_country_followers():
    intent = search_mod.parse_brief(
        "US kitchen gadget unboxing creators, female, 10K-300K followers")
    assert intent["niches"] == ["kitchen gadgets"]
    assert intent["countries"] == ["US"]
    assert intent["followers_min"] == 10_000
    assert intent["followers_max"] == 300_000


def test_parse_brief_does_not_add_x_platform_for_unboxing():
    intent = search_mod.parse_brief("kitchen gadget unboxing creators")
    assert "x" not in intent["platforms"]
    intent2 = search_mod.parse_brief("creators on X and TikTok")
    assert "x" in intent2["platforms"]
    assert "tiktok" in intent2["platforms"]


def test_search_ranks_kitchen_creators_first(store):
    out = search_mod.search_creators(
        store, "US kitchen gadget unboxing creators, 10K-300K followers")
    assert len(out["results"]) == 20
    top = out["results"][0]
    assert top["creator"]["niche"] == "kitchen gadgets"
    assert top["fit"] > 50
    # Scores are sorted descending.
    fits = [r["fit"] for r in out["results"]]
    assert fits == sorted(fits, reverse=True)


def test_search_filters_by_platform(store):
    out = search_mod.search_creators(store, "fitness creators on tiktok")
    assert out["results"]
    assert all(r["creator"]["platform"] == "tiktok" for r in out["results"])


def test_deep_search_on_x_falls_back_to_flash(store):
    out = search_mod.search_creators(store, "creators on X", mode="deep")
    assert out["mode"] == "flash"
    assert out["deep_on_x_unavailable"] is True


def test_lookalike_returns_same_niche_first(store):
    base = store.all("creators")[0]
    results = search_mod.lookalike(store, base["id"], limit=5)
    assert len(results) == 5
    assert results[0]["creator"]["niche"] == base["niche"]
    assert all(r["creator"]["id"] != base["id"] for r in results)


def test_lookalike_unknown_creator_empty(store):
    assert search_mod.lookalike(store, "cr-999") == []


def test_keyword_search_finds_posts(store):
    results = search_mod.keyword_search(store, "kitchen")
    assert results
    assert any("kitchen" in r["post"]["title"].lower() for r in results)


def test_hashtag_search_is_instagram_tiktok_only(store):
    results = search_mod.hashtag_search(store, "kitchen")
    assert results
    assert all(r["creator"]["platform"] in ("instagram", "tiktok")
               for r in results)


def test_thumbnail_search_matches_style_tags(store):
    results = search_mod.thumbnail_search(store, ["cinematic"])
    assert results
    assert all(r["style_matches"] >= 1 for r in results)


def test_competitor_analysis_returns_creators(store):
    results = search_mod.competitor_analysis(store, "kitchen")
    assert results


def test_email_lookup_found_and_missing(store):
    with_email = next(c for c in store.all("creators") if c.get("email"))
    assert search_mod.lookup_email(store, with_email["id"])["found"] is True
    without = next(c for c in store.all("creators") if not c.get("email"))
    assert search_mod.lookup_email(store, without["id"])["found"] is False


def test_bulk_email_lookup_limit(store):
    ids = [c["id"] for c in store.all("creators")]
    assert len(search_mod.bulk_email_lookup(store, ids)) == 60
    with pytest.raises(ValueError):
        search_mod.bulk_email_lookup(store, ids * 9)


def test_reverse_email_lookup(store):
    creator = next(c for c in store.all("creators") if c.get("email"))
    found = search_mod.reverse_email_lookup(store, creator["email"])
    assert found["id"] == creator["id"]
    assert search_mod.reverse_email_lookup(store, "nobody@example.com") is None


def test_csv_import_and_export_roundtrip(store):
    csv_text = ("handle,platform,display_name,niche,country,followers,"
                "engagement_rate,email\n"
                "testchef,instagram,Test Chef,food,US,45000,4.2,hi@testchef.com\n"
                "badrow,youtube,Bad Row,food,US,notanumber,4.2,\n")
    result = search_mod.import_creators_csv(store, csv_text)
    assert result["imported"] == 1
    assert len(result["errors"]) == 1
    imported = search_mod.reverse_email_lookup(store, "hi@testchef.com")
    assert imported is not None and imported["handle"] == "testchef"
    exported = search_mod.export_creators_csv(store, [imported["id"]])
    assert "testchef" in exported
    assert "instagram" in exported


def test_seed_is_idempotent(store):
    assert sample_data.seed(store) == 0
    assert len(store.all("creators")) == 60
