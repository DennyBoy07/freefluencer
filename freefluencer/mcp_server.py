"""Freefluencer — local MCP server (stdio JSON-RPC 2.0).

24 tools mirroring the original's creator-tool set, served locally and free.
The original's MCP covers search, lookups and reports only — not outreach,
negotiation, contracts or payouts. This one covers the same search/report
tools PLUS the workflow tools, because everything runs locally here.

Run: `python -m freefluencer mcp` (reads JSON-RPC lines on stdin).
"""
from __future__ import annotations

import json
import sys

from . import brief as brief_mod
from . import bulk as bulk_mod
from . import contracts as contracts_mod
from . import credits as credits_mod
from . import outreach as outreach_mod
from . import search as search_mod
from . import share as share_mod
from . import tracking as tracking_mod
from . import vetting as vetting_mod
from .store import Store

TOOLS = [
    {"name": "search_creators", "description": "AI creator search from a plain-language brief (flash mode).",
     "inputSchema": {"type": "object", "properties": {"brief": {"type": "string"}, "limit": {"type": "integer"}}, "required": ["brief"]}},
    {"name": "deep_search", "description": "Deep creator search with live-data refresh semantics (not available on X).",
     "inputSchema": {"type": "object", "properties": {"brief": {"type": "string"}, "limit": {"type": "integer"}}, "required": ["brief"]}},
    {"name": "get_creator", "description": "Full creator profile by id.",
     "inputSchema": {"type": "object", "properties": {"creator_id": {"type": "string"}}, "required": ["creator_id"]}},
    {"name": "get_creator_posts", "description": "Recent posts for a creator.",
     "inputSchema": {"type": "object", "properties": {"creator_id": {"type": "string"}}, "required": ["creator_id"]}},
    {"name": "lookalike_search", "description": "Creators similar to one you like.",
     "inputSchema": {"type": "object", "properties": {"creator_id": {"type": "string"}, "limit": {"type": "integer"}}, "required": ["creator_id"]}},
    {"name": "keyword_search", "description": "Search stored posts by keyword.",
     "inputSchema": {"type": "object", "properties": {"keyword": {"type": "string"}}, "required": ["keyword"]}},
    {"name": "hashtag_search", "description": "Search posts by hashtag (Instagram and TikTok only).",
     "inputSchema": {"type": "object", "properties": {"hashtag": {"type": "string"}}, "required": ["hashtag"]}},
    {"name": "thumbnail_search", "description": "Find creators by thumbnail style tags.",
     "inputSchema": {"type": "object", "properties": {"style_tags": {"type": "array", "items": {"type": "string"}}}, "required": ["style_tags"]}},
    {"name": "competitor_analysis", "description": "Find creators linked to a competitor.",
     "inputSchema": {"type": "object", "properties": {"competitor": {"type": "string"}}, "required": ["competitor"]}},
    {"name": "lookup_email", "description": "Look up a creator's public business email.",
     "inputSchema": {"type": "object", "properties": {"creator_id": {"type": "string"}}, "required": ["creator_id"]}},
    {"name": "bulk_email_lookup", "description": "Bulk email lookup, up to 500 creators.",
     "inputSchema": {"type": "object", "properties": {"creator_ids": {"type": "array", "items": {"type": "string"}}}, "required": ["creator_ids"]}},
    {"name": "reverse_email_lookup", "description": "Find a creator from an email address.",
     "inputSchema": {"type": "object", "properties": {"email": {"type": "string"}}, "required": ["email"]}},
    {"name": "audience_report", "description": "Audience report: gender, age, top countries.",
     "inputSchema": {"type": "object", "properties": {"creator_id": {"type": "string"}}, "required": ["creator_id"]}},
    {"name": "fake_follower_report", "description": "Fake-follower check (not available on X).",
     "inputSchema": {"type": "object", "properties": {"creator_id": {"type": "string"}}, "required": ["creator_id"]}},
    {"name": "create_campaign", "description": "Create a campaign from a brief (and optional product link).",
     "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}, "brief": {"type": "string"}, "product_link": {"type": "string"}}, "required": ["name", "brief"]}},
    {"name": "list_campaigns", "description": "List campaigns.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "build_personas", "description": "Build creator personas for a campaign brief.",
     "inputSchema": {"type": "object", "properties": {"campaign_id": {"type": "string"}, "brief": {"type": "string"}}, "required": ["campaign_id", "brief"]}},
    {"name": "draft_outreach", "description": "Draft a personalised outreach email for a creator.",
     "inputSchema": {"type": "object", "properties": {"creator_id": {"type": "string"}, "campaign_id": {"type": "string"}, "brand": {"type": "string"}}, "required": ["creator_id", "campaign_id"]}},
    {"name": "list_deals", "description": "List deals for a campaign.",
     "inputSchema": {"type": "object", "properties": {"campaign_id": {"type": "string"}}, "required": ["campaign_id"]}},
    {"name": "create_contract", "description": "Generate a contract from a deal's agreed terms.",
     "inputSchema": {"type": "object", "properties": {"deal_id": {"type": "string"}, "brand": {"type": "string"}}, "required": ["deal_id"]}},
    {"name": "track_post", "description": "Track a post link for a deal.",
     "inputSchema": {"type": "object", "properties": {"deal_id": {"type": "string"}, "creator_id": {"type": "string"}, "url": {"type": "string"}, "views": {"type": "integer"}, "likes": {"type": "integer"}}, "required": ["deal_id", "creator_id", "url"]}},
    {"name": "export_list", "description": "Export creators as CSV or JSON.",
     "inputSchema": {"type": "object", "properties": {"format": {"type": "string"}, "creator_ids": {"type": "array", "items": {"type": "string"}}}}},
    {"name": "bulk_send_invitations", "description": "Send personalised invitations to a shortlist at once (needs an approved bulk approval).",
     "inputSchema": {"type": "object", "properties": {"deal_ids": {"type": "array", "items": {"type": "string"}}, "approval_id": {"type": "string"}, "brand": {"type": "string"}}, "required": ["deal_ids", "approval_id"]}},
    {"name": "share_shortlist", "description": "Create a shareable link for a shortlist of creators.",
     "inputSchema": {"type": "object", "properties": {"creator_ids": {"type": "array", "items": {"type": "string"}}, "name": {"type": "string"}}, "required": ["creator_ids"]}},
]


class McpServer:
    def __init__(self, store: Store):
        self.store = store
        self.transport = outreach_mod.MockTransport()

    # -- dispatch ------------------------------------------------------
    def call(self, name: str, args: dict) -> dict:
        store = self.store
        if name == "search_creators":
            return search_mod.search_creators(store, args["brief"], mode="flash",
                                              limit=args.get("limit", 20))
        if name == "deep_search":
            return search_mod.search_creators(store, args["brief"], mode="deep",
                                              limit=args.get("limit", 20))
        if name == "get_creator":
            creator = store.get("creators", args["creator_id"])
            return {"creator": creator} if creator else {"error": "creator not found"}
        if name == "get_creator_posts":
            creator = store.get("creators", args["creator_id"])
            return {"posts": creator.get("posts", [])} if creator else {"error": "creator not found"}
        if name == "lookalike_search":
            return {"results": search_mod.lookalike(store, args["creator_id"], args.get("limit", 10))}
        if name == "keyword_search":
            return {"results": search_mod.keyword_search(store, args["keyword"])}
        if name == "hashtag_search":
            return {"results": search_mod.hashtag_search(store, args["hashtag"])}
        if name == "thumbnail_search":
            return {"results": search_mod.thumbnail_search(store, args["style_tags"])}
        if name == "competitor_analysis":
            return {"results": search_mod.competitor_analysis(store, args["competitor"])}
        if name == "lookup_email":
            return search_mod.lookup_email(store, args["creator_id"])
        if name == "bulk_email_lookup":
            return {"results": search_mod.bulk_email_lookup(store, args["creator_ids"])}
        if name == "reverse_email_lookup":
            creator = search_mod.reverse_email_lookup(store, args["email"])
            return {"creator": creator} if creator else {"found": False}
        if name == "audience_report":
            return vetting_mod.audience_report(store, args["creator_id"])
        if name == "fake_follower_report":
            return vetting_mod.fake_follower_report(store, args["creator_id"])
        if name == "create_campaign":
            return brief_mod.create_campaign(store, args["name"], args["brief"],
                                             args.get("product_link", ""))
        if name == "list_campaigns":
            return {"campaigns": store.all("campaigns")}
        if name == "build_personas":
            return {"personas": brief_mod.build_personas(store, args["campaign_id"], args["brief"])}
        if name == "draft_outreach":
            creator = store.get("creators", args["creator_id"])
            campaign = store.get("campaigns", args["campaign_id"])
            if not creator or not campaign:
                return {"error": "creator or campaign not found"}
            return {"draft": outreach_mod.draft_invitation(
                creator, campaign, brand=args.get("brand", "your brand"))}
        if name == "list_deals":
            return {"deals": store.find("deals", campaign_id=args["campaign_id"])}
        if name == "create_contract":
            return contracts_mod.generate_contract(store, args["deal_id"],
                                                   brand=args.get("brand", "your brand"))
        if name == "track_post":
            return tracking_mod.track_post(store, args["deal_id"], args["creator_id"],
                                           args["url"], views=args.get("views", 0),
                                           likes=args.get("likes", 0))
        if name == "export_list":
            fmt = args.get("format", "csv")
            if fmt == "json":
                return {"data": search_mod.export_creators_json(store, args.get("creator_ids"))}
            return {"data": search_mod.export_creators_csv(store, args.get("creator_ids"))}
        if name == "bulk_send_invitations":
            return bulk_mod.bulk_send(store, args["deal_ids"],
                                      outreach_mod.MockTransport(),
                                      args["approval_id"],
                                      brand=args.get("brand", "your brand"))
        if name == "share_shortlist":
            return share_mod.create_share_link(store, args["creator_ids"],
                                               name=args.get("name", ""))
        raise ValueError(f"unknown tool: {name}")

    # -- JSON-RPC loop ---------------------------------------------------
    def handle(self, request: dict) -> dict | None:
        method = request.get("method")
        req_id = request.get("id")
        if method == "initialize":
            return {"jsonrpc": "2.0", "id": req_id, "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "freefluencer", "version": "1.1.0"}}}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
        if method == "tools/call":
            params = request.get("params", {})
            try:
                result = self.call(params["name"], params.get("arguments", {}))
                return {"jsonrpc": "2.0", "id": req_id, "result": {
                    "content": [{"type": "text", "text": json.dumps(result, default=str)}]}}
            except Exception as exc:  # noqa: BLE001
                return {"jsonrpc": "2.0", "id": req_id, "error": {
                    "code": -32603, "message": str(exc)}}
        if method in ("ping", "notifications/initialized"):
            if req_id is None:
                return None
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if req_id is None:
            return None
        return {"jsonrpc": "2.0", "id": req_id, "error": {
            "code": -32601, "message": f"method not found: {method}"}}


def run_stdio(store: Store) -> None:
    server = McpServer(store)
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = server.handle(request)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
