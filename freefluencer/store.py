"""Freefluencer — local JSON store. Standard library only.

One JSON file holds every collection. Nothing leaves the machine.
"""
from __future__ import annotations

import json
import os
from typing import Any

COLLECTIONS = (
    "creators", "campaigns", "personas", "deals", "outreach", "contracts",
    "shipments", "reviews", "tracked_posts", "payouts", "members",
    "approvals", "usage", "webhooks", "shares", "integrations",
)


class Store:
    def __init__(self, path: str):
        self.path = path
        self.data: dict[str, Any] = {c: [] for c in COLLECTIONS}
        self.data["counters"] = {}
        self.load()

    def load(self) -> None:
        if os.path.exists(self.path):
            with open(self.path, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
            for key in COLLECTIONS:
                self.data[key] = raw.get(key, [])
            self.data["counters"] = raw.get("counters", {})
        else:
            self.save()

    def save(self) -> None:
        parent = os.path.dirname(self.path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.data, fh, indent=2, ensure_ascii=False)
        os.replace(tmp, self.path)

    def next_id(self, prefix: str) -> str:
        n = self.data["counters"].get(prefix, 0) + 1
        self.data["counters"][prefix] = n
        return f"{prefix}-{n:04d}"

    # -- generic collection helpers -------------------------------------
    def all(self, collection: str) -> list:
        return list(self.data.get(collection, []))

    def get(self, collection: str, obj_id: str) -> dict | None:
        for row in self.data.get(collection, []):
            if row.get("id") == obj_id:
                return row
        return None

    def put(self, collection: str, row: dict) -> dict:
        rows = self.data.setdefault(collection, [])
        for i, existing in enumerate(rows):
            if existing.get("id") == row.get("id"):
                rows[i] = row
                self.save()
                return row
        rows.append(row)
        self.save()
        return row

    def delete(self, collection: str, obj_id: str) -> bool:
        rows = self.data.get(collection, [])
        before = len(rows)
        self.data[collection] = [r for r in rows if r.get("id") != obj_id]
        if len(self.data[collection]) != before:
            self.save()
            return True
        return False

    def find(self, collection: str, **where) -> list:
        out = []
        for row in self.data.get(collection, []):
            if all(row.get(k) == v for k, v in where.items()):
                out.append(row)
        return out
