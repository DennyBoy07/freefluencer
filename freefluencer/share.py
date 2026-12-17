"""Freefluencer — shareable shortlist links.

The original lets you share a list link with colleagues to choose creators
together. A hosted public link would need hosting infrastructure, so this
clone issues a token link served by the local dashboard
(http://127.0.0.1:8765/share/<token>) — a read-only HTML view of the
shortlist that works for anyone on the same machine or network.
"""
from __future__ import annotations

import secrets

from .store import Store


def create_share_link(store: Store, creator_ids: list, name: str = "") -> dict:
    """Create a shareable link (token) for a list of creators."""
    creators = []
    for cid in creator_ids:
        creator = store.get("creators", cid)
        if creator:
            creators.append(creator)
    if not creators:
        raise ValueError("no known creators in the list")
    token = secrets.token_urlsafe(16)
    row = {"id": store.next_id("shr"), "token": token,
           "name": name or "Shortlist",
           "creator_ids": [c["id"] for c in creators]}
    store.put("shares", row)
    return {"token": token, "url": f"/share/{token}", "name": row["name"],
            "creators": len(creators), "share_id": row["id"]}


def get_shared_list(store: Store, token: str) -> dict | None:
    for row in store.all("shares"):
        if row.get("token") == token:
            creators = [store.get("creators", cid) for cid in row["creator_ids"]]
            return {"name": row["name"],
                    "creators": [c for c in creators if c]}
    return None


def render_shared_page(store: Store, token: str) -> str | None:
    """Read-only HTML page for a shared shortlist (dashboard route)."""
    shared = get_shared_list(store, token)
    if not shared:
        return None
    rows = "".join(
        f"<tr><td>@{c.get('handle')}</td><td>{c.get('display_name')}</td>"
        f"<td>{c.get('platform')}</td><td>{c.get('niche')}</td>"
        f"<td>{c.get('followers'):,}</td><td>{c.get('engagement_rate')}%</td>"
        f"<td>{c.get('email') or '—'}</td></tr>"
        for c in shared["creators"])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>Freefluencer shared shortlist — {shared['name']}</title>
<style>body{{font-family:sans-serif;max-width:900px;margin:2em auto;padding:0 1em}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccc;padding:6px 10px;text-align:left}}</style>
</head><body>
<h1>{shared['name']}</h1>
<p>Shared shortlist from Freefluencer — read-only. {len(shared['creators'])} creators.</p>
<table><tr><th>Handle</th><th>Name</th><th>Platform</th><th>Niche</th>
<th>Followers</th><th>Engagement</th><th>Email</th></tr>{rows}</table>
<p>Free, local, open-source influencer-marketing workspace.</p>
</body></html>"""
