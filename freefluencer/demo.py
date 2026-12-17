"""Freefluencer — offline demo: the whole campaign workflow end to end.

Seed index -> brief -> personas -> shortlist -> deal -> outreach draft ->
approve -> send (mock) -> reply -> negotiate -> contract -> sign both ->
ship -> script + final review -> track post -> report -> payout.
Nothing is sent for real; the mock transport records the emails.
"""
from __future__ import annotations

from . import brief as brief_mod
from . import bulk as bulk_mod
from . import contracts as contracts_mod
from . import credits as credits_mod
from . import negotiate as negotiate_mod
from . import outreach as outreach_mod
from . import payouts as payouts_mod
from . import pdfbrief as pdfbrief_mod
from . import sample_data
from . import search as search_mod
from . import share as share_mod
from . import tracking as tracking_mod
from . import vetting as vetting_mod
from .models import Deal
from .store import Store


def run_demo(store: Store, verbose: bool = True) -> dict:
    def say(text: str):
        if verbose:
            print(text)

    n = sample_data.seed(store)
    say(f"Seeded {n} creators into the local index.")
    brief_text = ("US kitchen gadget unboxing creators, female, "
                  "10K-300K followers")
    campaign = brief_mod.create_campaign(
        store, "Spring Kitchen Launch", brief_text,
        product_link="https://example.com/products/smart-chopper-pro")
    say(f"Campaign {campaign['id']}: {campaign['name']}")
    personas = brief_mod.build_personas(store, campaign["id"], brief_text)
    say(f"Personas: {len(personas)} — {personas[0]['name']}")
    shortlist = brief_mod.refined_shortlist(store, campaign["id"], brief_text, limit=5)
    say(f"Shortlist: {len(shortlist)} creators")
    top_result = next((r for r in shortlist if r["creator"].get("email")),
                      shortlist[0])
    top = top_result["creator"]
    say(f"Top match: {top['display_name']} (@{top['handle']}, {top['platform']}, "
        f"{top['followers']:,} followers, fit {top_result['fit']})")
    audience = vetting_mod.audience_report(store, top["id"])
    fake = vetting_mod.fake_follower_report(store, top["id"])
    say(f"Audience: {audience.get('female_pct')}% female, top countries "
        f"{audience.get('top_countries', [])[:3]}")
    say(f"Fake-follower check: {fake.get('real_pct')}% real")
    deal = Deal(id=store.next_id("deal"), campaign_id=campaign["id"],
                creator_id=top["id"], target_price=250.0,
                deliverables="1 unboxing video + 2 stories").to_dict()
    store.put("deals", deal)
    thread = outreach_mod.start_outreach(store, deal["id"], top, campaign,
                                         brand="Acme Kitchen", offer="Free product + $250")
    say("Drafted invitation (not sent yet).")
    approval = outreach_mod.request_approval(store, "send", thread["id"],
                                             f"Send invitation to @{top['handle']}")
    outreach_mod.approve(store, approval["id"])
    transport = outreach_mod.MockTransport()
    outreach_mod.send_invitation(store, thread["id"], transport, approval["id"])
    say(f"Sent invitation to {top.get('email')} (mock transport).")
    outreach_mod.record_reply(
        store, thread["id"],
        "Hi! Love the product. My rate is $400 for 1 video + 2 stories, "
        "50% upfront, usage rights for 6 months.")
    quote = negotiate_mod.extract_quote(thread["history"][-1]["text"])
    say(f"Extracted quote: fee ${quote['fee']:,.0f}, deliverables "
        f"{quote['deliverables']}, terms {list(quote['terms'])}")
    counter = negotiate_mod.draft_counter(top, quote, target_price=250.0)
    say("Drafted counter-offer toward $250 (needs review before sending).")
    deal["quoted_price"] = quote["fee"]
    deal["agreed_fee"] = 300.0
    deal["status"] = "negotiating"
    store.put("deals", deal)
    contract = contracts_mod.generate_contract(store, deal["id"], brand="Acme Kitchen")
    contracts_mod.sign_contract(store, contract["id"], "brand")
    contracts_mod.sign_contract(store, contract["id"], "creator")
    say(f"Contract {contract['id']} signed by both parties.")
    shipment = contracts_mod.record_shipment(store, deal["id"], tracking="TRK-12345")
    contracts_mod.update_shipment(store, shipment["id"], "delivered")
    say("Sample delivered.")
    script = contracts_mod.request_review(store, deal["id"], stage="script")
    contracts_mod.decide_review(store, script["id"], approve=True, notes="Script looks good.")
    final = contracts_mod.request_review(store, deal["id"], stage="final")
    contracts_mod.decide_review(store, final["id"], approve=True, notes="Video approved.")
    say("Script and final video approved.")
    post = tracking_mod.track_post(
        store, deal["id"], top["id"], "https://instagram.com/p/demo1",
        views=48200, likes=3910, comments_count=214,
        comments=["Love this! Just ordered one.", "Amazing quality, totally worth it.",
                  "Where did you buy this?"])
    say(f"Tracked post: {post['views']:,} views, sentiment {post['sentiment']}")
    report = tracking_mod.campaign_report(store, campaign["id"])
    say(f"Report: {report['total_views']:,} views, "
        f"{report['engagement']}% engagement, {report['posts_tracked']} posts tracked.")
    payouts_mod.deposit(store, 1000.0, note="demo wallet funding")
    payout = payouts_mod.request_payout(store, deal["id"], top["id"], 300.0,
                                        currency="USD", method="paypal")
    pay_approval = outreach_mod.request_approval(store, "payout", payout["id"],
                                                 f"Pay ${payout['amount']:,.0f} to @{top['handle']}")
    outreach_mod.approve(store, pay_approval["id"])
    payouts_mod.approve_payout(store, payout["id"], pay_approval["id"])
    payouts_mod.mark_payout_sent(store, payout["id"])
    say(f"Payout of ${payout['amount']:,.0f} approved and marked sent "
        f"(fee estimate ${payout['fee_estimate']:.2f}, no platform fee).")
    credits_mod.log_usage(store, "flash_search", units=5)
    credits_mod.log_usage(store, "audience_report", units=1)
    credits_mod.log_usage(store, "fake_follower_check", units=1)
    usage = credits_mod.usage_summary(store)
    say(f"Usage: {usage['actions_logged']} actions logged, "
        f"{usage['would_be_credits']} credits it would have cost elsewhere, "
        f"${usage['charged_credits']:.2f} charged here.")

    # v1.1 extras: PDF brief, bulk send to two more creators, shareable link.
    import os as _os
    import tempfile as _tf
    pdf_bytes = pdfbrief_mod.make_minimal_pdf(
        "US beauty creators for a new vitamin C serum, 50K-500K followers")
    with _tf.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(pdf_bytes)
        pdf_path = tmp.name
    try:
        pdf_text = pdfbrief_mod.extract_text_from_pdf(pdf_path)
        pdf_campaign = brief_mod.create_campaign(
            store, "PDF Brief Campaign", pdf_text)
        say(f"PDF brief extracted ({len(pdf_text)} chars) into campaign "
            f"{pdf_campaign['id']}.")
    finally:
        _os.unlink(pdf_path)
    bulk_deals = []
    for result in shortlist[1:]:
        if len(bulk_deals) >= 2:
            break
        creator = result["creator"]
        if not creator.get("email"):
            continue
        bulk_deal = Deal(id=store.next_id("deal"), campaign_id=campaign["id"],
                         creator_id=creator["id"], target_price=250.0,
                         deliverables="1 unboxing video + 2 stories").to_dict()
        store.put("deals", bulk_deal)
        bulk_deals.append(bulk_deal)
    bulk_approval = outreach_mod.request_approval(
        store, "bulk_send", ",".join(d["id"] for d in bulk_deals),
        f"Bulk send invitations to {len(bulk_deals)} creators")
    outreach_mod.approve(store, bulk_approval["id"])
    bulk_out = bulk_mod.bulk_send(store, [d["id"] for d in bulk_deals],
                                  transport, bulk_approval["id"],
                                  brand="Acme Kitchen",
                                  offer="Free product + $250")
    say(f"Bulk send: {bulk_out['sent_count']} invitations sent at once.")
    share_link = share_mod.create_share_link(
        store, [r["creator"]["id"] for r in shortlist],
        name="Spring Kitchen Launch — shortlist")
    say(f"Shareable shortlist: http://127.0.0.1:8765{share_link['url']}")

    campaign["status"] = "done"
    store.put("campaigns", campaign)
    deal["status"] = "done"
    store.put("deals", deal)
    say("Demo complete — campaign done end to end, free.")
    return {"campaign": campaign, "deal": deal, "report": report,
            "usage": usage,
            "emails_sent_mock": len(transport.sent),
            "bulk_sent": bulk_out["sent_count"],
            "share_url": share_link["url"],
            "pdf_brief_campaign": pdf_campaign["id"]}
