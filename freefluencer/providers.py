"""Freefluencer — BYOK provider slots.

Free by default: the template engine works offline for every AI-flavoured
step (drafting, negotiation). If the user supplies a model key, the same
steps can call a real model instead. No key is ever required.

Supported (optional): Ollama (local, free), OpenAI, Anthropic Claude,
Google Gemini — all via plain HTTP, standard library only.
"""
from __future__ import annotations

import json
import os
import re
import urllib.request

PROVIDER_ENV = {
    "ollama": "FREEFLUENCER_OLLAMA_URL",      # e.g. http://localhost:11434
    "openai": "FREEFLUENCER_OPENAI_KEY",
    "anthropic": "FREEFLUENCER_ANTHROPIC_KEY",
    "gemini": "FREEFLUENCER_GEMINI_KEY",
}


def configured_providers() -> list:
    """Which BYOK providers are configured right now."""
    found = []
    if os.environ.get(PROVIDER_ENV["ollama"]):
        found.append("ollama")
    for name in ("openai", "anthropic", "gemini"):
        if os.environ.get(PROVIDER_ENV[name]):
            found.append(name)
    return found


def _post_json(url: str, payload: dict, headers: dict | None = None,
               timeout: int = 60) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    for key, value in (headers or {}).items():
        req.add_header(key, value)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def generate(provider: str, prompt: str, model: str | None = None) -> str:
    """Generate text with a BYOK provider. Raises on failure — callers fall
    back to the offline template engine."""
    if provider == "ollama":
        base = os.environ[PROVIDER_ENV["ollama"]].rstrip("/")
        out = _post_json(f"{base}/api/generate", {
            "model": model or "llama3.1", "prompt": prompt, "stream": False})
        return out.get("response", "").strip()
    if provider == "openai":
        out = _post_json("https://api.openai.com/v1/chat/completions", {
            "model": model or "gpt-4o-mini",
            "messages": [{"role": "user", "content": prompt}]},
            {"Authorization": f"Bearer {os.environ[PROVIDER_ENV['openai']]}"})
        return out["choices"][0]["message"]["content"].strip()
    if provider == "anthropic":
        out = _post_json("https://api.anthropic.com/v1/messages", {
            "model": model or "claude-sonnet-4-20250514",
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": prompt}]},
            {"x-api-key": os.environ[PROVIDER_ENV["anthropic"]],
             "anthropic-version": "2023-06-01"})
        return "".join(b.get("text", "") for b in out.get("content", [])).strip()
    if provider == "gemini":
        key = os.environ[PROVIDER_ENV["gemini"]]
        out = _post_json(
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model or 'gemini-2.0-flash'}:generateContent?key={key}",
            {"contents": [{"parts": [{"text": prompt}]}]})
        cands = out.get("candidates", [])
        if not cands:
            return ""
        return "".join(p.get("text", "") for p in
                       cands[0].get("content", {}).get("parts", [])).strip()
    raise ValueError(f"unknown provider: {provider}")


def generate_or_template(provider: str | None, prompt: str,
                         template: str) -> str:
    """Try the BYOK provider; fall back to the offline template on any
    failure or when no provider is configured."""
    if provider:
        try:
            text = generate(provider, prompt)
            if text:
                return text
        except Exception:
            pass
    return template


def describe_image(provider: str | None, image_b64: str,
                   prompt: str = ("Describe this thumbnail in 3-6 short style "
                                  "tags, comma-separated (e.g. clean, "
                                  "cinematic, fast-cut, talking-head).")) -> list:
    """BYOK vision slot for thumbnail-style search: ask a vision model to
    return style tags for a thumbnail image (base64-encoded). Returns a list
    of tags, or [] when no vision provider is configured or the call fails —
    callers fall back to stored tag matching."""
    if not provider:
        return []
    try:
        if provider == "ollama":
            base = os.environ[PROVIDER_ENV["ollama"]].rstrip("/")
            out = _post_json(f"{base}/api/generate", {
                "model": "llava", "prompt": prompt, "stream": False,
                "images": [image_b64]})
            text = out.get("response", "")
        elif provider == "openai":
            out = _post_json("https://api.openai.com/v1/chat/completions", {
                "model": "gpt-4o-mini",
                "messages": [{"role": "user", "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url",
                     "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}]}]},
                {"Authorization": f"Bearer {os.environ[PROVIDER_ENV['openai']]}"})
            text = out["choices"][0]["message"]["content"]
        else:
            return []
    except Exception:
        return []
    tags = [t.strip().lower().strip(".,") for t in re.split(r"[,;]", text)]
    return [t for t in tags if t and len(t) <= 30][:8]


def pdf_to_text(path: str) -> str:
    """Extract text from a PDF brief. Requires a BYOK PDF tool — the stdlib
    has no PDF parser, so this is a documented slot: install `pypdf` and set
    FREEFLUENCER_PDF_TOOL=1, or paste the brief as text instead."""
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "PDF briefs need pypdf (pip install pypdf) or paste the brief as "
            "plain text instead") from exc
    reader = PdfReader(path)
    return "\n".join((page.extract_text() or "") for page in reader.pages)
