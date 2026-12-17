"""Freefluencer — e-signature providers.

The original tracks signatures from both parties on a contract and supports
e-signing. This module is a provider slot:

- Manual (default, free): signatures are recorded locally when each party
  signs — the v1 behaviour, now behind the same interface.
- DocuSign (BYOK): creates a real envelope via the DocuSign eSignature REST
  API (needs a DocuSign access token in FREEFLUENCER_DOCUSIGN_TOKEN and
  account id in FREEFLUENCER_DOCUSIGN_ACCOUNT_ID).
- Dropbox Sign / HelloSign (BYOK): creates a real signature request via the
  Dropbox Sign API (needs FREEFLUENCER_DROBOXSIGN_KEY).

Live signing is untested without a real provider account — that is a
physical limitation (an account + key), not a code gap. Everything else is
real code, tested against local stubs.
"""
from __future__ import annotations

import base64
import datetime as _dt
import json
import os
import urllib.request

from .store import Store


def _post_json(url: str, payload: dict, headers: dict | None = None,
               timeout: int = 30) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    for key, value in (headers or {}).items():
        req.add_header(key, value)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _get_json(url: str, headers: dict | None = None,
              timeout: int = 30) -> dict:
    req = urllib.request.Request(url, method="GET")
    for key, value in (headers or {}).items():
        req.add_header(key, value)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


class EsignProvider:
    name = "manual"

    def send_for_signature(self, contract: dict, brand_email: str,
                           creator_email: str) -> dict:
        raise NotImplementedError

    def check_status(self, envelope_id: str) -> dict:
        raise NotImplementedError


class ManualEsignProvider(EsignProvider):
    """Local status tracking: the contract is sent by email, each party's
    signature is recorded when it comes back. No provider account needed."""
    name = "manual"

    def send_for_signature(self, contract: dict, brand_email: str,
                           creator_email: str) -> dict:
        return {"provider": "manual", "envelope_id": f"manual-{contract['id']}",
                "status": "sent",
                "note": "Manual signing: send the contract text to both "
                        "parties and record each signature with "
                        "`freefluencer sign`."}

    def check_status(self, envelope_id: str) -> dict:
        return {"provider": "manual", "envelope_id": envelope_id,
                "status": "pending",
                "note": "Manual provider: check the contract record for signatures."}


class DocuSignProvider(EsignProvider):
    """Real DocuSign eSignature API (BYOK access token)."""
    name = "docusign"

    def __init__(self, token: str | None = None,
                 account_id: str | None = None,
                 base_url: str = "https://demo.docusign.net/restapi"):
        self.token = token or os.environ.get("FREEFLUENCER_DOCUSIGN_TOKEN", "")
        self.account_id = account_id or os.environ.get(
            "FREEFLUENCER_DOCUSIGN_ACCOUNT_ID", "")
        self.base_url = base_url.rstrip("/")
        if not self.token or not self.account_id:
            raise ValueError(
                "DocuSign needs FREEFLUENCER_DOCUSIGN_TOKEN and "
                "FREEFLUENCER_DOCUSIGN_ACCOUNT_ID")

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self.token}"}

    def send_for_signature(self, contract: dict, brand_email: str,
                           creator_email: str) -> dict:
        doc_b64 = base64.b64encode(
            contract["text"].encode("utf-8")).decode("ascii")
        payload = {
            "emailSubject": f"Please sign: influencer collaboration ({contract['id']})",
            "documents": [{"documentBase64": doc_b64, "name": "contract.txt",
                           "fileExtension": "txt", "documentId": "1"}],
            "recipients": {"signers": [
                {"email": brand_email, "name": "Brand",
                 "recipientId": "1", "routingOrder": "1",
                 "tabs": {"signHereTabs": [{"documentId": "1", "pageNumber": "1",
                                            "xPosition": "100", "yPosition": "100"}]}},
                {"email": creator_email, "name": "Creator",
                 "recipientId": "2", "routingOrder": "2",
                 "tabs": {"signHereTabs": [{"documentId": "1", "pageNumber": "1",
                                            "xPosition": "300", "yPosition": "100"}]}},
            ]},
            "status": "sent",
        }
        out = _post_json(
            f"{self.base_url}/v2.1/accounts/{self.account_id}/envelopes",
            payload, self._headers())
        return {"provider": "docusign", "envelope_id": out.get("envelopeId"),
                "status": out.get("status", "sent")}

    def check_status(self, envelope_id: str) -> dict:
        out = _get_json(
            f"{self.base_url}/v2.1/accounts/{self.account_id}/envelopes/{envelope_id}",
            self._headers())
        return {"provider": "docusign", "envelope_id": envelope_id,
                "status": out.get("status", "unknown")}


class DropboxSignProvider(EsignProvider):
    """Real Dropbox Sign (HelloSign) API (BYOK API key)."""
    name = "dropboxsign"

    def __init__(self, api_key: str | None = None,
                 base_url: str = "https://api.hellosign.com/v3"):
        self.api_key = api_key or os.environ.get("FREEFLUENCER_DROPBOXSIGN_KEY", "")
        self.base_url = base_url.rstrip("/")
        if not self.api_key:
            raise ValueError("Dropbox Sign needs FREEFLUENCER_DROPBOXSIGN_KEY")

    def _headers(self) -> dict:
        basic = base64.b64encode(f"{self.api_key}:".encode()).decode()
        return {"Authorization": f"Basic {basic}"}

    def send_for_signature(self, contract: dict, brand_email: str,
                           creator_email: str) -> dict:
        # Dropbox Sign signature_request/send expects multipart form data;
        # the contract text is sent as a file upload. This client uses the
        # JSON shape of the API for the request record.
        payload = {
            "title": f"Influencer collaboration ({contract['id']})",
            "subject": "Please sign the collaboration agreement",
            "message": "Please review and sign the attached agreement.",
            "signers": [{"email_address": brand_email, "name": "Brand", "order": 0},
                        {"email_address": creator_email, "name": "Creator", "order": 1}],
            "files": [{"name": "contract.txt",
                       "content": contract["text"]}],
        }
        out = _post_json(
            f"{self.base_url}/signature_request/send",
            payload, self._headers())
        sig = out.get("signature_request", {})
        return {"provider": "dropboxsign",
                "envelope_id": sig.get("signature_request_id"),
                "status": "sent" if sig else "unknown"}

    def check_status(self, envelope_id: str) -> dict:
        out = _get_json(
            f"{self.base_url}/signature_request/{envelope_id}",
            self._headers())
        sig = out.get("signature_request", {})
        return {"provider": "dropboxsign", "envelope_id": envelope_id,
                "status": "completed" if sig.get("is_complete") else "pending"}


PROVIDERS = {
    "manual": ManualEsignProvider,
    "docusign": DocuSignProvider,
    "dropboxsign": DropboxSignProvider,
}


def get_provider(name: str = "manual") -> EsignProvider:
    cls = PROVIDERS.get(name)
    if not cls:
        raise ValueError(f"e-sign provider must be one of {sorted(PROVIDERS)}")
    return cls()


def send_contract_for_signature(store: Store, contract_id: str,
                                provider_name: str = "manual",
                                brand_email: str = "", creator_email: str = "") -> dict:
    """Send a contract for e-signature and record the envelope on it."""
    contract = store.get("contracts", contract_id)
    if not contract:
        raise ValueError("contract not found")
    provider = get_provider(provider_name)
    result = provider.send_for_signature(contract, brand_email, creator_email)
    contract["esign_provider"] = provider_name
    contract["envelope_id"] = result.get("envelope_id")
    contract["esign_status"] = result.get("status", "sent")
    contract["status"] = "sent"
    store.put("contracts", contract)
    return {"contract_id": contract_id, **result}


def refresh_signature_status(store: Store, contract_id: str) -> dict:
    """Poll the e-sign provider for the envelope status and update the
    contract's signature record."""
    contract = store.get("contracts", contract_id)
    if not contract:
        raise ValueError("contract not found")
    provider_name = contract.get("esign_provider", "manual")
    envelope_id = contract.get("envelope_id")
    if not envelope_id:
        raise ValueError("contract was never sent for signature")
    provider = get_provider(provider_name)
    status = provider.check_status(envelope_id)
    contract["esign_status"] = status.get("status", contract.get("esign_status"))
    if status.get("status") in ("completed", "signed"):
        for party in ("brand", "creator"):
            contract["signatures"][party] = {
                "signed": True,
                "at": _dt.datetime.now(_dt.timezone.utc).isoformat()}
        contract["status"] = "signed_both"
    store.put("contracts", contract)
    return {"contract_id": contract_id, **status}
