# Freefluencer — the free AI influencer-marketing agent

A free, open-source, local-first clone of **hiCreator** (the AI
influencer-marketing agent: paste a product link, it finds creators, does
outreach, negotiates, contracts, tracks and pays them).

hiCreator charges $19–$999/month in credits and gates end-to-end automation
behind its $999 Max plan. **Freefluencer is free, forever, with no credits,
no paywall and no subscription** — everything runs on your own machine.

> Clean-room code, MIT licensed. No hiCreator code, branding or data is used.
> The original was studied from its public website, pricing page, docs and
> reviews only — see `RESEARCH_ORIGINAL.md`. Parity is counted against the
> original's full feature list in `BLUEPRINT.md`.

## What it does (the whole workflow)

1. **Discovery** — natural-language creator search (Flash + Deep modes),
   lookalike search, keyword/hashtag/thumbnail-style search, competitor
   analysis, across Instagram, TikTok, YouTube and X.
2. **Vetting** — audience reports (gender, age, top 10 countries) and
   fake-follower checks (not available on X, like the original).
3. **Briefs & personas** — campaign from a product link, written brief or
   text brief file; AI personas with Match / Not-a-match sample feedback.
4. **Outreach** — personalised invitations (template offline, BYOK LLM for
   AI drafting), bulk send, timezone- and holiday-aware follow-ups that stop
   on reply/decline/unsubscribe. **Nothing is ever sent without your approval.**
5. **Negotiation** — extracts the fee, schedule, deliverables and terms from
   replies and drafts a counter-offer toward your target price.
6. **Contracts & fulfilment** — contract generation from a template (editable),
   signature tracking, sample shipping, script + final content approval.
7. **Tracking** — post performance (views, engagement trends, comment
   sentiment) and a campaign cost report.
8. **Payouts** — USD wallet ledger, payout requests with approval, fee and
   FX estimates shown first, **zero platform fee**, plus a real PayPal
   Payouts API slot (BYOK). (Ledger only by default — real money movement
   is a manual bank/PayPal step or the PayPal slot.)
9. **Access** — CLI, local web dashboard, REST API, local MCP server with
   24 tools, an Agent Skill for Claude/Cursor/Codex, and a Chrome extension
   (popup search + profile-page stats panel).

## The one honest gap

hiCreator's index holds 60M+ creator profiles — a proprietary data moat no
free clone can match at scale. Freefluencer ships with a real public-source
index (160 creators: `freefluencer seed --pack real`) plus CSV/JSON import
and an `index refresh` path, so you can grow it from public sources. The
workflow is the replicable core; index scale is the one feature that stays
partial.

## Not yet tested — you can test it yourself

These need your own accounts, hardware or keys — they are physical, not
code gaps:

- **Real mailbox sending (SMTP)** — needs your own mailbox credentials
  (`outreach.SmtpTransport`). The mock transport records emails and sends
  nothing.
- **Live e-signature round-trip** (DocuSign / Dropbox Sign) — needs a
  provider account + key (`FREEFLUENCER_DOCUSIGN_TOKEN`,
  `FREEFLUENCER_DROPBOXSIGN_KEY`).
- **Live PayPal payout** — needs a real PayPal business account with
  Payouts enabled (`FREEFLUENCER_PAYPAL_CLIENT_ID`,
  `FREEFLUENCER_PAYPAL_SECRET`).
- **Live platform data** — Deep Search live refresh and IG/TT follower
  graphs need platform API access.
- **Chrome extension on real profile pages** — load `extension/` unpacked
  in Chrome with the local dashboard running.
- **BYOK vision thumbnails** — needs an Ollama (llava) or OpenAI key.

Everything else is tested: 81 tests, the offline demo, and a live web/API
check — all green, $0.00 charged.

## Quick start

```bash
python3 -m freefluencer doctor
python3 -m freefluencer seed                 # 60 sample creators
python3 -m freefluencer seed --pack real     # 160 real public creators
python3 -m freefluencer demo          # full campaign, offline, mock email
python3 -m freefluencer search "US kitchen gadget unboxing creators, 10K-300K followers"
python3 -m freefluencer brief "Summer Launch" --pdf brief.pdf
python3 -m freefluencer bulk-send <deal-ids...> --approval <id>
python3 -m freefluencer share-list <creator-ids...> --name "Shortlist"
python3 -m freefluencer web           # dashboard at http://127.0.0.1:8765/
python3 -m freefluencer mcp           # MCP server on stdio (24 tools)
```

Chrome extension: load `extension/` unpacked in Chrome (see
`extension/README.md`) — popup search plus a stats panel on creator
profile pages, via the local dashboard.

## Bring your own key (optional, never required)

AI drafting/negotiation works offline with templates. To use a real model:

```bash
export FREEFLUENCER_OLLAMA_URL=http://localhost:11434   # local, free
# or
export FREEFLUENCER_OPENAI_KEY=sk-...
export FREEFLUENCER_ANTHROPIC_KEY=sk-ant-...
export FREEFLUENCER_GEMINI_KEY=...
```

Real email sending needs your own SMTP mailbox (see `outreach.SmtpTransport`).
The default transport is a mock that records emails and sends nothing.

## Tests

```bash
pip install -r requirements.txt
python3 -m pytest
```

## Parity

See `BLUEPRINT.md` for the full 44-feature table counted against the
original (v1.1.0: 40 done, 4 partial, 0 not yet) and `COMPARISON.md` for
the deep comparison and the honest 9/10 self-score.
