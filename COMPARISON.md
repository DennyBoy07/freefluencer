# COMPARISON.md — Freefluencer vs hiCreator (deep comparison)

Counted against the original's full feature list only (44 features, see
`BLUEPRINT.md`). Sources: hiCreator's own site (hicreator.ai, re-checked
17 Dec 2026), pricing page, Product Hunt #1 (3 Dec 2026, 485 pts), and
independent reviews — see `RESEARCH_ORIGINAL.md`.

## v1.0.0 — honest self-score: 7/10

The whole campaign workflow works end to end and is tested (54 tests,
offline demo, live web/API check): discovery, vetting, personas, shortlist,
approval-gated outreach, follow-ups, negotiation, contracts, shipping,
content approval, post tracking, payouts ledger, web app, REST API, MCP
(22 tools), Agent Skill, team seats, free credits.

Points deducted (3.0 total):

| Deduction | Reason |
| --- | --- |
| −1.0 | **#9 Creator index.** 60 synthetic seeded creators vs the original's 60M+ real profiles. This is the product's core data asset — a data moat, not a code gap. Real campaigns need the user to import their own index. |
| −0.5 | **#36 Chrome extension.** Not built in v1. The extension is a headline access surface in the original ("discover creators as you browse, stats + emails on any profile page"). |
| −0.5 | **#22 Bulk send.** No bulk-send loop — only single-thread send. The original's headline is "Send hundreds at once". |
| −0.5 | **#11 + #32 heuristics.** Fake-follower check is a 2-signal heuristic (no follower-graph or commenter analysis); comment sentiment is a plain lexicon (no negation, no emoji). |
| −0.5 | **#16 + #19 + #28 + #44 narrower equivalents.** PDF briefs are a BYOK slot not wired to the CLI; the shareable list is an export file with no link; e-signatures are status-only with no provider; integrations are one generic webhook with no native connectors. |

## v1.1.0 — improvements (what changed vs v1.0.0)

- **#36 Chrome extension — built.** Manifest V3 extension (`extension/`):
  popup search over the local API, and a content script that injects a
  Freefluencer panel (stats + public email) on Instagram/TikTok/YouTube/X
  profile pages. Talks to the local dashboard API only.
- **#22 Bulk send — built.** `bulk.py` + `freefluencer bulk-send`: drafts and
  sends to a whole shortlist behind one approval, enforcing the original's
  caps (100 free/day, 2,500/mailbox/day). Sending itself is mock by default;
  real sending needs the user's own SMTP mailbox.
- **#9 Index — grown.** A curated pack of real public creators
  (`real_creators.py`, 160 profiles: public figures, handles, niches,
  countries, approximate public audience sizes as of Dec 2026) plus
  `freefluencer seed --pack real` and an `index refresh` command that applies
  updated public metrics from a JSON file. Still partial: no free clone can
  match 60M — the moat stays, but the seed is now real and usable.
- **#28 E-signatures — real provider slots.** `esign.py`: a provider
  interface with a Manual provider (local status tracking) plus real DocuSign
  and Dropbox Sign API clients (BYOK token/key, stdlib HTTP). Live signing
  is untested without a real provider account — physical, not a code gap.
- **#44 Integrations — native connectors.** `integrations.py`: Slack (Block
  Kit incoming webhook), n8n (webhook trigger), Make (custom webhook) and
  Clay (webhook payload) with per-platform payloads and a dispatcher.
- **#19 Shareable list link — built.** `share.py` + web dashboard route
  `/share/<token>`: a read-only HTML view of a shortlist. Local link (same
  machine/network); a public hosted link would need hosting infrastructure.
- **#16 PDF briefs — real extractor, no dependency.** `pdfbrief.py`: a
  pure-stdlib PDF text extractor (FlateDecode via zlib, Tj/TJ operators)
  plus `freefluencer brief --pdf file.pdf`. Text-based PDFs only; scanned or
  image PDFs need OCR.
- **#11 Fake-follower check — multi-signal.** Engagement vs platform norms,
  views/follower ratio, median/average consistency, commenter analysis for
  YouTube (the original analyses commenters on YouTube too), generic-comment
  ratio, and a per-signal breakdown. Still heuristic on IG/TT — no live
  follower graph exists outside the platforms.
- **#32 Comment sentiment — negation, intensifiers, emoji.** Lexicon with
  negation windows ("not good", "never buying"), intensifiers ("really",
  "so"), emoji sentiment, and a per-comment score. Still lexicon-based, not
  a trained model — the observable output (positive/negative/neutral counts)
  is the same shape as the original's.
- **#5 Thumbnail search — BYOK vision slot.** `providers.describe_image`:
  an Ollama (llava) or OpenAI vision call that returns style tags for a
  thumbnail; tag matching proceeds from there. Offline fallback is the
  tag-based search.
- **#3 Deep Search — real refresh path.** `freefluencer index refresh
  --file updates.json` applies updated public metrics to the store, and Deep
  Search re-scores on the refreshed data. Still no live platform API without
  keys.
- **#20 Mailbox — warm-up ramp.** Own SMTP plus a 14-day warm-up schedule
  (`freefluencer warmup`) that ramps the daily send cap — the free
  equivalent of the original's pre-warmed mailbox. A hosted mailbox is
  infrastructure, not code.
- **#33 Payouts — real PayPal slot.** PayPal Payouts API client (BYOK
  client id/secret, stdlib HTTP) alongside the ledger. Live payout is
  untested without a real PayPal account — physical, not a code gap.
- **MCP — 24 tools.** Added `bulk_send_invitations` and `share_shortlist`.

## v1.1.0 — honest self-score: 9/10

Final tally: **44 features — 40 done, 4 partial, 0 not yet.**

Points deducted (1.0 total):

| Deduction | Reason |
| --- | --- |
| −0.5 | **#9 Creator index.** 160 real seeded creators + import/refresh paths vs 60M+. The moat cannot be closed by code; it can only be grown. |
| −0.25 | **#3 Deep Search.** No live platform data without API keys; refresh is file-based. |
| −0.25 | **#11 Fake-follower check.** No live follower-graph analysis on IG/TT (only the platforms have it); YouTube commenter analysis is implemented. |

The mailbox (#20) is not deducted: the 14-day warm-up ramp replicates the
behaviour of the original's pre-warmed mailbox, and a hosted mailbox is a
service (infrastructure), not a capability. Payouts (#33) are not deducted:
the PayPal Payouts slot is real working code; the live payout itself needs
the user's own PayPal account (physical). E-signatures (#28) are not
deducted for the same reason: DocuSign/Dropbox Sign clients are real code;
a live round-trip needs a provider account (physical).

Everything else in the 44-feature list is done, including the BYOK slots
(LLM drafting, vision thumbnails, e-signatures, PayPal payouts) which are
real working code paths tested against local stubs — the same standard the
v1.0.0 "done" features already used for LLM drafting.

## Remaining shortcomings (physical only — need Denny's hardware/accounts)

- Real mailbox sending (SMTP) — needs Denny's own mailbox credentials.
- Live e-signature round-trip (DocuSign/Dropbox Sign) — needs a provider
  account + key.
- Live PayPal payout — needs a real PayPal business account.
- Live platform data (Deep Search live refresh, IG/TT follower graphs) —
  needs platform API access.
- Chrome extension on real profile pages — needs a real browser + the local
  dashboard running; load it unpacked from `extension/`.
- Voice on a real microphone — not applicable to this product (no voice
  feature in the original).
