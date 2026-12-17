"""Freefluencer — local web dashboard + REST API (stdlib http.server).

Read-only views plus approval actions. Nothing leaves the machine.
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import search as search_mod
from . import share as share_mod
from . import tracking as tracking_mod
from .store import Store


def _page(store: Store) -> str:
    campaigns = store.all("campaigns")
    creators = store.all("creators")
    deals = store.all("deals")
    rows = "".join(
        f"<tr><td>{c.get('id')}</td><td>{c.get('name')}</td>"
        f"<td>{c.get('status')}</td></tr>" for c in campaigns)
    deal_rows = "".join(
        f"<tr><td>{d.get('id')}</td><td>{d.get('creator_id')}</td>"
        f"<td>{d.get('status')}</td></tr>" for d in deals)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>Freefluencer — free hiCreator clone</title>
<style>body{{font-family:sans-serif;max-width:900px;margin:2em auto;padding:0 1em}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccc;padding:6px 10px;text-align:left}}</style>
</head><body>
<h1>Freefluencer</h1>
<p>Free, local, open-source influencer-marketing workspace. {len(creators)} creators in the local index. {len(campaigns)} campaigns. {len(deals)} deals.</p>
<h2>Campaigns</h2>
<table><tr><th>ID</th><th>Name</th><th>Status</th></tr>{rows}</table>
<h2>Deals</h2>
<table><tr><th>ID</th><th>Creator</th><th>Status</th></tr>{deal_rows}</table>
<h2>API</h2>
<ul>
<li><code>GET /api/creators</code> — all creators</li>
<li><code>GET /api/search?q=&lt;brief&gt;</code> — ranked creator search</li>
<li><code>GET /api/campaigns</code> — campaigns</li>
<li><code>GET /api/deals?campaign=&lt;id&gt;</code> — deals</li>
<li><code>GET /api/creator-by-handle?platform=&lt;p&gt;&amp;handle=&lt;h&gt;</code> — one creator (Chrome extension)</li>
<li><code>GET /share/&lt;token&gt;</code> — shared shortlist (read-only)</li>
<li><code>GET /api/report?campaign=&lt;id&gt;</code> — campaign report</li>
</ul>
<p>Free by default — no credits, no paywall. Nothing leaves this machine.</p>
</body></html>"""


def make_handler(store: Store):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # keep the console quiet
            pass

        def _json(self, obj, status: int = 200):
            body = json.dumps(obj, default=str).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):  # noqa: N802
            parsed = urlparse(self.path)
            query = parse_qs(parsed.query)
            if parsed.path == "/":
                body = _page(store).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if parsed.path == "/api/creators":
                self._json({"creators": store.all("creators")})
                return
            if parsed.path == "/api/search":
                brief = query.get("q", [""])[0]
                self._json(search_mod.search_creators(store, brief))
                return
            if parsed.path == "/api/campaigns":
                self._json({"campaigns": store.all("campaigns")})
                return
            if parsed.path == "/api/deals":
                campaign = query.get("campaign", [""])[0]
                deals = store.find("deals", campaign_id=campaign) if campaign else store.all("deals")
                self._json({"deals": deals})
                return
            if parsed.path == "/api/creator-by-handle":
                platform = query.get("platform", [""])[0].lower()
                handle = query.get("handle", [""])[0].lower().lstrip("@")
                found = None
                for c in store.all("creators"):
                    if (c.get("platform") == platform
                            and c.get("handle", "").lower() == handle):
                        found = c
                        break
                if found:
                    self._json({"creator": found})
                else:
                    self._json({"creator": None}, status=404)
                return
            if parsed.path.startswith("/share/"):
                token = parsed.path[len("/share/"):]
                page = share_mod.render_shared_page(store, token)
                if page is None:
                    self._json({"error": "share link not found"}, status=404)
                    return
                body = page.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if parsed.path == "/api/report":
                campaign = query.get("campaign", [""])[0]
                self._json(tracking_mod.campaign_report(store, campaign))
                return
            self._json({"error": "not found"}, status=404)

    return Handler


def run_web(store: Store, host: str = "127.0.0.1", port: int = 8765) -> None:
    server = ThreadingHTTPServer((host, port), make_handler(store))
    print(f"Freefluencer dashboard: http://{host}:{port}/  (Ctrl+C to stop)")
    server.serve_forever()
