"""Freefluencer — CLI entry point.

Usage: python -m freefluencer <command> [options]
Run `python -m freefluencer --help` for the full list.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from . import brief as brief_mod
from . import bulk as bulk_mod
from . import contracts as contracts_mod
from . import credits as credits_mod
from . import demo as demo_mod
from . import esign as esign_mod
from . import integrations as integrations_mod
from . import mcp_server as mcp_mod
from . import negotiate as negotiate_mod
from . import outreach as outreach_mod
from . import payouts as payouts_mod
from . import pdfbrief as pdfbrief_mod
from . import providers as providers_mod
from . import real_creators
from . import sample_data
from . import search as search_mod
from . import share as share_mod
from . import tracking as tracking_mod
from . import vetting as vetting_mod
from . import webapp as webapp_mod
from .models import Deal
from .store import Store

DEFAULT_STORE = os.path.expanduser("~/.freefluencer/store.json")


def _store(path: str | None) -> Store:
    return Store(path or DEFAULT_STORE)


def _show_creator(c: dict) -> str:
    return (f"{c['id']} @{c['handle']} ({c['platform']}) — {c['display_name']} | "
            f"{c['niche']} | {c['country']} | {c['followers']:,} followers | "
            f"{c['engagement_rate']}% engagement | avg {c['avg_views']:,} views | "
            f"email: {c.get('email') or '—'}")


def main(argv: list | None = None) -> int:
    parser = argparse.ArgumentParser(prog="freefluencer",
                                     description="Freefluencer — the free AI influencer-marketing agent.")
    parser.add_argument("--store", default=None, help="path to the local store JSON")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="check the environment")
    p = sub.add_parser("seed", help="seed the local creator index")
    p.add_argument("--pack", choices=["sample", "real"], default="sample",
                   help="sample = 60 synthetic creators; real = 160 real public creators")
    sub.add_parser("demo", help="run the full offline campaign demo")

    p = sub.add_parser("brief", help="create a campaign from a PDF brief, product link or text")
    p.add_argument("name")
    p.add_argument("--pdf", default=None, help="PDF brief file (text extracted locally)")
    p.add_argument("--link", default="", help="product link")
    p.add_argument("--text", default="", help="written brief text")

    p = sub.add_parser("search", help="ranked creator search from a brief")
    p.add_argument("brief")
    p.add_argument("--mode", choices=["flash", "deep"], default="flash")
    p.add_argument("--limit", type=int, default=10)

    p = sub.add_parser("lookalike", help="creators similar to one you like")
    p.add_argument("creator_id")
    p.add_argument("--limit", type=int, default=10)

    p = sub.add_parser("keyword", help="search posts by keyword")
    p.add_argument("keyword")
    p = sub.add_parser("hashtag", help="search posts by hashtag (IG/TT only)")
    p.add_argument("hashtag")
    p = sub.add_parser("thumbnail", help="find creators by thumbnail style tags")
    p.add_argument("tags", nargs="+")
    p.add_argument("--vision-provider", choices=["ollama", "openai"], default=None,
                   help="BYOK vision model that reads style tags from a thumbnail image")
    p.add_argument("--image", default=None, help="base64 thumbnail image file (with --vision-provider)")
    p = sub.add_parser("competitor", help="find creators linked to a competitor")
    p.add_argument("competitor")

    p = sub.add_parser("vet", help="audience + fake-follower reports for a creator")
    p.add_argument("creator_id")
    p = sub.add_parser("email", help="look up a creator's public email")
    p.add_argument("creator_id")
    p = sub.add_parser("reverse-email", help="find a creator from an email")
    p.add_argument("email")

    p = sub.add_parser("campaign", help="create a campaign")
    p.add_argument("name")
    p.add_argument("--brief", required=True)
    p.add_argument("--link", default="")
    p = sub.add_parser("personas", help="build creator personas for a campaign")
    p.add_argument("campaign_id")
    p.add_argument("--brief", required=True)
    p = sub.add_parser("shortlist", help="refined shortlist (respects persona feedback)")
    p.add_argument("campaign_id")
    p.add_argument("--brief", required=True)
    p.add_argument("--limit", type=int, default=10)
    p = sub.add_parser("feedback", help="mark a persona sample Match / Not a match")
    p.add_argument("persona_id")
    p.add_argument("creator_id")
    p.add_argument("verdict", choices=["match", "not a match"])

    p = sub.add_parser("deal", help="add a creator to a campaign as a deal")
    p.add_argument("campaign_id")
    p.add_argument("creator_id")
    p.add_argument("--target-price", type=float, default=None)
    p.add_argument("--deliverables", default="")

    p = sub.add_parser("outreach", help="draft an outreach invitation for a deal")
    p.add_argument("deal_id")
    p.add_argument("--brand", default="your brand")
    p.add_argument("--offer", default="")
    p = sub.add_parser("approvals", help="list pending approvals")
    p = sub.add_parser("approve", help="approve an approval by id")
    p.add_argument("approval_id")
    p = sub.add_parser("send", help="send a drafted invitation (needs approved approval)")
    p.add_argument("thread_id")
    p.add_argument("--approval", required=True)
    p = sub.add_parser("bulk-send", help="send invitations to a whole shortlist at once (needs approved bulk approval)")
    p.add_argument("deal_ids", nargs="+")
    p.add_argument("--approval", required=True)
    p.add_argument("--brand", default="your brand")
    p.add_argument("--offer", default="")
    p = sub.add_parser("share-list", help="create a shareable link for a shortlist")
    p.add_argument("creator_ids", nargs="+")
    p.add_argument("--name", default="")
    p = sub.add_parser("reply", help="record a creator reply")
    p.add_argument("thread_id")
    p.add_argument("--text", required=True)
    p.add_argument("--kind", choices=["reply", "decline", "unsubscribe"], default="reply")
    p = sub.add_parser("followup", help="send the next follow-up if due")
    p.add_argument("thread_id")
    p.add_argument("--approval", default=None, help="approval id (needed for follow-up 3)")

    p = sub.add_parser("negotiate", help="extract a quote and draft a counter-offer")
    p.add_argument("deal_id")
    p.add_argument("--reply-text", required=True)
    p.add_argument("--target-price", type=float, required=True)

    p = sub.add_parser("contract", help="generate a contract from a deal")
    p.add_argument("deal_id")
    p.add_argument("--brand", default="your brand")
    p = sub.add_parser("sign", help="record a contract signature")
    p.add_argument("contract_id")
    p.add_argument("party", choices=["brand", "creator"])
    p = sub.add_parser("ship", help="record a sample shipment")
    p.add_argument("deal_id")
    p.add_argument("--tracking", default="")
    p = sub.add_parser("ship-status", help="update a shipment status")
    p.add_argument("shipment_id")
    p.add_argument("status", choices=["pending", "shipped", "delivered"])
    p = sub.add_parser("review", help="request/decide a script or final review")
    p.add_argument("deal_id")
    p.add_argument("--stage", choices=["script", "final"], default="script")
    p.add_argument("--approve", action="store_true")
    p.add_argument("--changes", action="store_true")
    p.add_argument("--notes", default="")

    p = sub.add_parser("track", help="track a post link for a deal")
    p.add_argument("deal_id")
    p.add_argument("--url", required=True)
    p.add_argument("--views", type=int, default=0)
    p.add_argument("--likes", type=int, default=0)
    p.add_argument("--comments", type=int, default=0)
    p = sub.add_parser("report", help="campaign performance + cost report")
    p.add_argument("campaign_id")

    p = sub.add_parser("wallet", help="show wallet balance")
    p = sub.add_parser("deposit", help="add funds to the payout wallet (ledger only)")
    p.add_argument("amount", type=float)
    p = sub.add_parser("payout", help="request a creator payout")
    p.add_argument("deal_id")
    p.add_argument("--amount", type=float, required=True)
    p.add_argument("--currency", default="USD")
    p.add_argument("--method", choices=["bank", "paypal"], default="bank")
    p = sub.add_parser("payout-approve", help="approve a payout (needs approved approval)")
    p.add_argument("payout_id")
    p.add_argument("--approval", required=True)
    p = sub.add_parser("payout-send", help="mark a payout sent (manual bank/PayPal step)")
    p.add_argument("payout_id")
    p = sub.add_parser("payout-live", help="send an approved payout for real via PayPal Payouts (BYOK)")
    p.add_argument("payout_id")
    p = sub.add_parser("esign", help="send a contract for e-signature")
    p.add_argument("contract_id")
    p.add_argument("--provider", choices=["manual", "docusign", "dropboxsign"], default="manual")
    p.add_argument("--brand-email", default="")
    p.add_argument("--creator-email", default="")
    p = sub.add_parser("esign-status", help="poll the e-sign provider for a contract's signature status")
    p.add_argument("contract_id")
    p = sub.add_parser("warmup", help="show the mailbox warm-up ramp (free equivalent of a pre-warmed mailbox)")
    p.add_argument("--start", type=int, default=10)
    p.add_argument("--target", type=int, default=100)
    p.add_argument("--days", type=int, default=14)

    p = sub.add_parser("index", help="import/export the creator index")
    p.add_argument("action", choices=["import", "export"])
    p.add_argument("--file", default=None)
    p.add_argument("--format", choices=["csv", "json"], default="csv")
    p = sub.add_parser("member", help="add a workspace member")
    p.add_argument("name")
    p.add_argument("email")
    p.add_argument("--role", choices=["owner", "member"], default="member")
    p = sub.add_parser("webhook", help="register a generic webhook (Slack/n8n/Make/Clay)")
    p.add_argument("url")
    p = sub.add_parser("integrate", help="register a native connector (Slack / n8n / Make / Clay)")
    p.add_argument("platform", choices=["slack", "n8n", "make", "clay"])
    p.add_argument("url")
    p = sub.add_parser("notify", help="send a test event to the native connectors")
    p.add_argument("event")
    p.add_argument("--payload", default="{}")
    p = sub.add_parser("refresh", help="refresh the creator index with updated public metrics (JSON file)")
    p.add_argument("--file", required=True)
    p = sub.add_parser("usage", help="show the usage ledger (what it would have cost)")
    p = sub.add_parser("mcp", help="run the local MCP server on stdio")
    p = sub.add_parser("web", help="run the local web dashboard")
    p.add_argument("--port", type=int, default=8765)

    args = parser.parse_args(argv)
    store = _store(args.store)
    cmd = args.cmd

    try:
        if cmd == "doctor":
            print(f"Freefluencer OK. Store: {store.path}")
            print(f"BYOK providers configured: {providers_mod.configured_providers() or 'none (template mode)'}")
            print(f"Creators in index: {len(store.all('creators'))}")
            return 0
        if cmd == "seed":
            if args.pack == "real":
                print(f"Seeded {real_creators.seed_real(store)} real public creators.")
            else:
                print(f"Seeded {sample_data.seed(store)} creators.")
            return 0
        if cmd == "brief":
            if args.pdf:
                text = pdfbrief_mod.extract_text_from_pdf(args.pdf)
                brief_text = text
                link = args.link
            elif args.link:
                info = brief_mod.brief_from_product_link(args.link)
                brief_text, link = info["brief"], args.link
            elif args.text:
                brief_text, link = args.text, args.link
            else:
                print("brief needs --pdf, --link or --text", file=sys.stderr)
                return 1
            campaign = brief_mod.create_campaign(store, args.name, brief_text, link)
            print(f"Created campaign {campaign['id']}: {campaign['name']}")
            print(f"Brief: {brief_text[:200]}")
            return 0
        if cmd == "demo":
            demo_mod.run_demo(store)
            return 0
        if cmd == "search":
            out = search_mod.search_creators(store, args.brief, mode=args.mode, limit=args.limit)
            credits_mod.log_usage(store, "deep_search" if args.mode == "deep" else "flash_search",
                                  units=len(out["results"]))
            print(f"Mode: {out['mode']}" + (" (Deep Search unavailable on X — flash used)" if out["deep_on_x_unavailable"] else ""))
            for r in out["results"]:
                print(f"  fit {r['fit']:>5}  {_show_creator(r['creator'])}")
            return 0
        if cmd == "lookalike":
            for r in search_mod.lookalike(store, args.creator_id, args.limit):
                print(f"  sim {r['similarity']:>5}  {_show_creator(r['creator'])}")
            return 0
        if cmd == "keyword":
            for r in search_mod.keyword_search(store, args.keyword):
                print(f"  {_show_creator(r['creator'])} — {r['post'].get('title')}")
            return 0
        if cmd == "hashtag":
            for r in search_mod.hashtag_search(store, args.hashtag):
                print(f"  {_show_creator(r['creator'])} — {r['post'].get('title')}")
            return 0
        if cmd == "thumbnail":
            image_b64 = None
            if args.image:
                with open(args.image, "rb") as fh:
                    import base64 as _b64
                    image_b64 = _b64.b64encode(fh.read()).decode("ascii")
            for r in search_mod.thumbnail_search(store, args.tags,
                                                 vision_provider=args.vision_provider,
                                                 image_b64=image_b64):
                print(f"  styles {r['style_matches']}  {_show_creator(r['creator'])}")
            return 0
        if cmd == "competitor":
            for r in search_mod.competitor_analysis(store, args.competitor):
                print(f"  {_show_creator(r['creator'])} — {r['post'].get('title', '')}")
            return 0
        if cmd == "vet":
            print(json.dumps(vetting_mod.audience_report(store, args.creator_id), indent=2))
            print(json.dumps(vetting_mod.fake_follower_report(store, args.creator_id), indent=2))
            credits_mod.log_usage(store, "audience_report")
            credits_mod.log_usage(store, "fake_follower_check")
            return 0
        if cmd == "email":
            print(json.dumps(search_mod.lookup_email(store, args.creator_id), indent=2))
            return 0
        if cmd == "reverse-email":
            creator = search_mod.reverse_email_lookup(store, args.email)
            print(_show_creator(creator) if creator else "No creator found for that email.")
            return 0
        if cmd == "campaign":
            campaign = brief_mod.create_campaign(store, args.name, args.brief, args.link)
            print(f"Created campaign {campaign['id']}: {campaign['name']}")
            return 0
        if cmd == "personas":
            for persona in brief_mod.build_personas(store, args.campaign_id, args.brief):
                print(f"{persona['id']} {persona['name']}: {persona['description']}")
                print(f"  samples: {persona['sample_creator_ids']}")
            return 0
        if cmd == "shortlist":
            for r in brief_mod.refined_shortlist(store, args.campaign_id, args.brief, args.limit):
                print(f"  fit {r['fit']:>5}  {_show_creator(r['creator'])}")
            return 0
        if cmd == "feedback":
            brief_mod.apply_persona_feedback(store, args.persona_id, args.creator_id, args.verdict)
            print(f"Recorded '{args.verdict}' for {args.creator_id}.")
            return 0
        if cmd == "deal":
            deal = Deal(id=store.next_id("deal"), campaign_id=args.campaign_id,
                        creator_id=args.creator_id, target_price=args.target_price,
                        deliverables=args.deliverables).to_dict()
            store.put("deals", deal)
            print(f"Deal {deal['id']} created.")
            return 0
        if cmd == "outreach":
            deal = store.get("deals", args.deal_id)
            creator = store.get("creators", deal["creator_id"])
            campaign = store.get("campaigns", deal["campaign_id"])
            thread = outreach_mod.start_outreach(store, deal["id"], creator, campaign,
                                                 brand=args.brand)
            print(f"Thread {thread['id']} drafted:\n{thread['history'][0]['text']}")
            approval = outreach_mod.request_approval(store, "send", thread["id"],
                                                     f"Send invitation to @{creator['handle']}")
            print(f"Approval needed before sending: {approval['id']} "
                  f"(run: freefluencer approve {approval['id']})")
            return 0
        if cmd == "approvals":
            for a in outreach_mod.pending_approvals(store):
                print(f"{a['id']} [{a['kind']}] {a['summary']}")
            return 0
        if cmd == "approve":
            outreach_mod.approve(store, args.approval_id)
            print(f"Approved {args.approval_id}.")
            return 0
        if cmd == "send":
            out = outreach_mod.send_invitation(store, args.thread_id,
                                               outreach_mod.MockTransport(), args.approval)
            print(f"Sent (mock transport): {out['thread']['status']}")
            return 0
        if cmd == "bulk-send":
            out = bulk_mod.bulk_send(store, args.deal_ids,
                                     outreach_mod.MockTransport(), args.approval,
                                     brand=args.brand, offer=args.offer)
            print(f"Bulk send: {out['sent_count']} sent, {len(out['skipped'])} skipped "
                  f"(no email), {len(out['errors'])} errors. "
                  f"Free emails left today: {out['free_today_remaining']}.")
            for err in out["errors"]:
                print(f"  ! {err['deal_id']}: {err['reason']}")
            return 0
        if cmd == "share-list":
            link = share_mod.create_share_link(store, args.creator_ids, name=args.name)
            print(f"Shareable list: http://127.0.0.1:8765{link['url']} "
                  f"({link['creators']} creators, token {link['token'][:8]}…)")
            return 0
        if cmd == "reply":
            outreach_mod.record_reply(store, args.thread_id, args.text, args.kind)
            print(f"Recorded {args.kind}.")
            return 0
        if cmd == "followup":
            out = outreach_mod.send_followup(store, args.thread_id,
                                             outreach_mod.MockTransport(), args.approval)
            print(f"Follow-up {out['followup_no']} sent (mock transport).")
            return 0
        if cmd == "negotiate":
            deal = store.get("deals", args.deal_id)
            creator = store.get("creators", deal["creator_id"])
            quote = negotiate_mod.extract_quote(args.reply_text)
            print(f"Quote: fee ${quote['fee']}, deliverables {quote['deliverables']}, terms {quote['terms']}")
            print(negotiate_mod.draft_counter(creator, quote, args.target_price))
            return 0
        if cmd == "contract":
            contract = contracts_mod.generate_contract(store, args.deal_id, brand=args.brand)
            print(f"Contract {contract['id']} generated (draft).")
            print(contract["text"])
            return 0
        if cmd == "sign":
            contract = contracts_mod.sign_contract(store, args.contract_id, args.party)
            print(f"Contract status: {contract['status']}")
            return 0
        if cmd == "ship":
            shipment = contracts_mod.record_shipment(store, args.deal_id, tracking=args.tracking)
            print(f"Shipment {shipment['id']} recorded.")
            return 0
        if cmd == "ship-status":
            shipment = contracts_mod.update_shipment(store, args.shipment_id, args.status)
            print(f"Shipment {shipment['id']}: {shipment['status']}")
            return 0
        if cmd == "review":
            if args.approve or args.changes:
                review = store.find("reviews", deal_id=args.deal_id, stage=args.stage)
                if not review:
                    print("No review requested yet — request one first.")
                    return 1
                contracts_mod.decide_review(store, review[-1]["id"], args.approve, args.notes)
                print(f"Review {args.stage}: {'approved' if args.approve else 'changes requested'}")
            else:
                review = contracts_mod.request_review(store, args.deal_id, stage=args.stage)
                print(f"Review {review['id']} requested ({args.stage}).")
            return 0
        if cmd == "track":
            deal = store.get("deals", args.deal_id)
            post = tracking_mod.track_post(store, args.deal_id, deal["creator_id"],
                                           args.url, views=args.views, likes=args.likes,
                                           comments_count=args.comments)
            print(f"Tracked post {post['id']}: {post['views']:,} views.")
            return 0
        if cmd == "report":
            print(json.dumps(tracking_mod.campaign_report(store, args.campaign_id), indent=2))
            return 0
        if cmd == "wallet":
            print(f"Wallet balance: ${payouts_mod.wallet_balance(store):,.2f}")
            return 0
        if cmd == "deposit":
            payouts_mod.deposit(store, args.amount)
            print(f"Deposited ${args.amount:,.2f}. Balance: ${payouts_mod.wallet_balance(store):,.2f}")
            return 0
        if cmd == "payout":
            payout = payouts_mod.request_payout(store, args.deal_id,
                                                store.get("deals", args.deal_id)["creator_id"],
                                                args.amount, args.currency, args.method)
            print(f"Payout {payout['id']}: ${payout['amount']:,.2f} {payout['currency']} "
                  f"via {payout['method']} (fee est. ${payout['fee_estimate']:.2f}, "
                  f"no platform fee). Approval needed before it can be sent.")
            approval = outreach_mod.request_approval(store, "payout", payout["id"],
                                                     f"Pay ${payout['amount']:,.2f} for deal {args.deal_id}")
            print(f"Approval: {approval['id']}")
            return 0
        if cmd == "payout-approve":
            payouts_mod.approve_payout(store, args.payout_id, args.approval)
            print(f"Payout {args.payout_id} approved.")
            return 0
        if cmd == "payout-send":
            payouts_mod.mark_payout_sent(store, args.payout_id)
            print(f"Payout {args.payout_id} marked sent.")
            return 0
        if cmd == "payout-live":
            out = payouts_mod.send_payout_live(store, args.payout_id)
            print(f"Payout {args.payout_id} sent via PayPal (batch "
                  f"{out.get('paypal_batch_id')}).")
            return 0
        if cmd == "esign":
            out = esign_mod.send_contract_for_signature(
                store, args.contract_id, provider_name=args.provider,
                brand_email=args.brand_email, creator_email=args.creator_email)
            print(f"Contract {args.contract_id} sent for signature via "
                  f"{out['provider']} (envelope {out.get('envelope_id')}).")
            return 0
        if cmd == "esign-status":
            out = esign_mod.refresh_signature_status(store, args.contract_id)
            print(f"Contract {args.contract_id}: e-sign status {out.get('status')}.")
            return 0
        if cmd == "warmup":
            for day in outreach_mod.warmup_schedule(args.start, args.target, args.days):
                print(f"Day {day['day']:>2}: up to {day['daily_cap']} emails/day")
            return 0
        if cmd == "index":
            if args.action == "import":
                with open(args.file, "r", encoding="utf-8") as fh:
                    result = search_mod.import_creators_csv(store, fh.read())
                print(f"Imported {result['imported']} creators.")
                for err in result["errors"]:
                    print(f"  ! {err}")
            else:
                text = (search_mod.export_creators_json(store) if args.format == "json"
                        else search_mod.export_creators_csv(store))
                if args.file:
                    with open(args.file, "w", encoding="utf-8") as fh:
                        fh.write(text)
                    print(f"Exported to {args.file}.")
                else:
                    print(text)
            return 0
        if cmd == "member":
            member = credits_mod.add_member(store, args.name, args.email, args.role)
            print(f"Member {member['id']}: {member['name']} ({member['role']})")
            return 0
        if cmd == "webhook":
            hook = credits_mod.add_webhook(store, args.url)
            print(f"Webhook {hook['id']} registered.")
            return 0
        if cmd == "integrate":
            row = integrations_mod.register_integration(store, args.platform, args.url)
            print(f"Native {args.platform} connector {row['id']} registered.")
            return 0
        if cmd == "notify":
            results = integrations_mod.notify_integrations(
                store, args.event, json.loads(args.payload))
            for r in results:
                print(f"{r['platform']}: {'ok' if r.get('ok') else 'failed'} "
                      f"({r.get('status') or r.get('error')})")
            if not results:
                print("No native connectors registered for this event.")
            return 0
        if cmd == "refresh":
            with open(args.file, "r", encoding="utf-8") as fh:
                updates = json.load(fh)
            result = search_mod.refresh_index(store, updates)
            print(f"Refreshed {result['updated']} creators; "
                  f"unknown ids: {result['unknown'] or 'none'}.")
            return 0
        if cmd == "usage":
            print(json.dumps(credits_mod.usage_summary(store), indent=2))
            return 0
        if cmd == "mcp":
            mcp_mod.run_stdio(store)
            return 0
        if cmd == "web":
            webapp_mod.run_web(store, port=args.port)
            return 0
        return 0
    except (ValueError, PermissionError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
