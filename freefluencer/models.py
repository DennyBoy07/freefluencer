"""Freefluencer — data models. Standard library only.

Clean-room code. No hiCreator code, branding or data is used.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


def _dc(cls):
    return dataclass(cls)


@_dc
class Creator:
    id: str = ""
    handle: str = ""
    platform: str = ""  # instagram | tiktok | youtube | x
    display_name: str = ""
    niche: str = ""
    country: str = ""
    language: str = "en"
    followers: int = 0
    engagement_rate: float = 0.0  # percent
    avg_views: int = 0
    median_views: int = 0
    email: str | None = None
    audience: dict = field(default_factory=dict)  # female_pct, male_pct, age buckets, top_countries
    fake: dict = field(default_factory=dict)  # real_pct, influencer_pct, suspicious_pct
    posts: list = field(default_factory=list)  # [{title, views, likes, comments, hashtags, style_tags}]
    comments_sample: list = field(default_factory=list)  # sample comment strings

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Creator":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@_dc
class Campaign:
    id: str = ""
    name: str = ""
    brief: str = ""
    product_link: str = ""
    status: str = "draft"  # draft | active | done
    created: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Campaign":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@_dc
class Persona:
    id: str = ""
    campaign_id: str = ""
    name: str = ""
    description: str = ""
    sample_creator_ids: list = field(default_factory=list)
    feedback: dict = field(default_factory=dict)  # creator_id -> "match" | "not a match"

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Persona":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@_dc
class Deal:
    id: str = ""
    campaign_id: str = ""
    creator_id: str = ""
    status: str = "shortlisted"
    # shortlisted | contacted | replied | negotiating | contracted | shipped
    # | content_approved | paid | done | declined | unsubscribed
    target_price: float | None = None
    quoted_price: float | None = None
    agreed_fee: float | None = None
    deliverables: str = ""
    terms: str = ""
    contract_id: str | None = None
    payout_id: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Deal":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@_dc
class Outreach:
    id: str = ""
    deal_id: str = ""
    creator_id: str = ""
    status: str = "draft"  # draft | sent | replied | declined | unsubscribed | stopped
    followups_sent: int = 0
    last_sent: str = ""
    next_due: str = ""
    history: list = field(default_factory=list)  # [{kind, text, at}]

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Outreach":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@_dc
class Contract:
    id: str = ""
    deal_id: str = ""
    text: str = ""
    status: str = "draft"  # draft | sent | signed_brand | signed_creator | signed_both
    signatures: dict = field(default_factory=dict)  # party -> {"signed": bool, "at": str}

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Contract":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@_dc
class Shipment:
    id: str = ""
    deal_id: str = ""
    status: str = "pending"  # pending | shipped | delivered
    tracking: str = ""
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Shipment":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@_dc
class ContentReview:
    id: str = ""
    deal_id: str = ""
    stage: str = "script"  # script | final
    status: str = "pending"  # pending | approved | changes_requested
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "ContentReview":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@_dc
class TrackedPost:
    id: str = ""
    deal_id: str = ""
    creator_id: str = ""
    url: str = ""
    views: int = 0
    likes: int = 0
    comments_count: int = 0
    sentiment: dict = field(default_factory=dict)  # positive, negative, neutral counts

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "TrackedPost":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@_dc
class Payout:
    id: str = ""
    deal_id: str = ""
    creator_id: str = ""
    amount: float = 0.0
    currency: str = "USD"
    method: str = "bank"  # bank | paypal
    status: str = "draft"  # draft | approved | sent
    fee_estimate: float = 0.0
    fx_rate: float = 1.0

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Payout":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@_dc
class Member:
    id: str = ""
    name: str = ""
    email: str = ""
    role: str = "member"  # owner | member

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Member":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@_dc
class Approval:
    id: str = ""
    kind: str = ""  # send | followup3 | price | contract | content | payout
    ref_id: str = ""
    summary: str = ""
    status: str = "pending"  # pending | approved | rejected
    created: str = ""
    decided: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Approval":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


def model_to_dict(obj: Any) -> dict:
    return asdict(obj)
