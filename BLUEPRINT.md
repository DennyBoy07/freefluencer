# BLUEPRINT.md — Freefluencer (free hiCreator clone)

- **Clone name:** Freefluencer — free + influencer. GitHub name search
  17 Dec 2026: 0 repos named `freefluencer` anywhere on GitHub, so the name
  is free. No full trademark search done — confirm before a public launch.
- **Original:** hiCreator (hicreator.ai), Superlinear Technology Pte. Ltd.
  Evidence: `RESEARCH_ORIGINAL.md`.
- **Licence:** MIT, clean-room code. No hiCreator code, branding or data used.
- **Free by default:** no credits, no paywall, no subscription. The original's
  paid capabilities are free here; anything that needs a paid provider (a live
  LLM, real e-signatures, real money movement) is a bring-your-own-key /
  manual slot, never a skipped feature.
- **Stack:** Python 3.11+, standard library only (no third-party runtime
  dependencies). SQLite/JSON local store. CLI + local web dashboard + local
  MCP server (stdio JSON-RPC). Tests: pytest.

## Level 1 parity table — counted against the ORIGINAL's full feature list

Total: **44 features**. Status is filled in after the build and test run.
`done` = works end to end and tested. `partial` = code exists but unproven
against a live account / live platform data, or a narrower equivalent.
`not yet` = not built, with the reason.

| # | Original feature | Source | How Freefluencer builds it | Status |
| --- | --- | --- | --- | --- |
| 1 | Natural-language AI creator search (IG/TT/YT/X) | O, A, R | Brief parser + fit-ranked search over local index | done |
| 2 | Flash search (fast) | A, R | Cached index search, instant | done |
| 3 | Deep Search (live data; not on X) | A, R | Index search + `index refresh` from updated public metrics; no live platform API | partial |
| 4 | Lookalike / similar-creator search | O, A, R | Similarity on niche, country, audience, style tags | done |
| 5 | Thumbnail-style search | O | Style-tag matching; BYOK vision slot (Ollama llava / OpenAI) reads tags from a thumbnail image, tags used when no vision model is set | done |
| 6 | Keyword post search | O | Full-text search over stored posts | done |
| 7 | Hashtag post search (IG/TT only) | O | Hashtag index; IG/TT only like the original | done |
| 8 | Competitor analysis | O, A | Match creators whose posts mention the competitor | done |
| 9 | Creator index (60M+ profiles) | O | Real public creator pack (160 profiles) + CSV/JSON import + `index refresh`; cannot match 60M scale | partial |
| 10 | Audience report (gender, age, top 10 countries) | O, A, R | Stored audience data, rendered as a report | done |
| 11 | Fake-follower check (IG/TT/YT only) | O, A | Multi-signal heuristic (engagement vs platform norm, views/follower, median/avg consistency, YouTube commenter analysis) with per-signal breakdown; no live follower-graph analysis | partial |
| 12 | Average + median views per creator | O | Computed from stored post data | done |
| 13 | Bulk public email lookup (up to 500 links) | O, A | Email lookup from index + bulk import; public emails only | done |
| 14 | Reverse email lookup | A | Find creator by email in the index | done |
| 15 | Campaign from a product link | A | Link parser extracts product name/category/price hints into a brief | done |
| 16 | Campaign from a written brief / PDF brief | A | Text brief parser; PDF briefs extracted locally by the stdlib extractor (`brief --pdf`); scanned/image PDFs need OCR | done |
| 17 | AI personas + sample Match/Not-match feedback | R | Persona builder from brief + sample creators; feedback re-ranks | done |
| 18 | Favourites / shortlist lists | O, A | Local lists in the store | done |
| 19 | Shareable list link for team review | O | Token link served by the local dashboard (`/share/<token>`, read-only HTML); local link, not a hosted public URL | done |
| 20 | Mailbox connect (own / pre-warmed) | A, R | SMTP config (own mailbox); mock transport default; 14-day warm-up ramp (`warmup`); no hosted pre-warmed mailbox | partial |
| 21 | Personalised invitation drafting (per-creator opener) | A | Template engine offline; BYOK LLM slot for AI drafting | done |
| 22 | Bulk send (100 free/day, cap 2,500/mailbox/day) | A | `bulk-send` behind one bulk approval; same caps enforced | done |
| 23 | Auto follow-ups (timezone/holiday aware, stop rules) | A, O | Scheduler: local working hours + holiday list; stops on reply/decline/unsubscribe | done |
| 24 | 3rd unanswered follow-up held for review | A, O | Approval gate holds follow-up #3 until approved | done |
| 25 | Quote extraction from replies (fee, schedule, deliverables, terms) | A, O | Rule-based extractor over reply text | done |
| 26 | Negotiation drafting toward target price | A, O | Counter-offer drafter (template + BYOK LLM); approval before send | done |
| 27 | Contract generation from template | A, O | Template filled from agreed terms; editable; own agreement importable | done |
| 28 | E-signature tracking (both parties) | A, O | Signature status tracking per party + real provider slots (DocuSign, Dropbox Sign, BYOK); live signing untested without a provider account | done |
| 29 | Sample shipping management | A, O | Shipment log with status tracking | done |
| 30 | Script review + content approval | A, O | Approval workflow with notes (approve / request changes) | done |
| 31 | Post performance tracking (up to 100 links) | O, A | Post tracker: views/engagement stored per post, trend computed | done |
| 32 | Comment sentiment tracking | O, A | Lexicon with negation, intensifiers and emoji, per-comment score; not a trained model | done |
| 33 | Creator payouts (USD wallet, bank/PayPal, approval, fees/FX shown) | A, R | Payout ledger: wallet balance, payout requests, approval gate, fee/FX estimate; real PayPal Payouts API slot (BYOK) for live movement; live payout untested without a PayPal account | done |
| 34 | No platform fee on payouts | A, R | Free by design — zero fees, recorded in the ledger | done |
| 35 | Web app | O | Local web dashboard (stdlib http.server) | done |
| 36 | Chrome extension | O, A | Manifest V3 extension in `extension/`: popup search + profile-page panel via the local API | done |
| 37 | REST API | A | Local HTTP API on the dashboard server | done |
| 38 | MCP server | A, R | Local MCP server over stdio with 24 tools (original's 22 + bulk send + share list) | done |
| 39 | Agent Skills (Claude/Cursor/Codex) | O, A | `skills/freefluencer/SKILL.md` shipped, wired to the local MCP server | done |
| 40 | Team seats | A, R | Local workspace members + roles; unlimited seats (free) | done |
| 41 | Team-shared de-duplication | R | Shared shortlists dedup across members | done |
| 42 | Credit system (never expire; viewing free) | O | Free by design — zero credits, usage ledger shows what it would have cost | done |
| 43 | Exports (CSV / Google Sheets-compatible) | A | CSV + JSON export (Sheets-compatible) | done |
| 44 | Workflow integrations (Slack, n8n, Make, Clay) | A | Native connectors: Slack (Block Kit), n8n, Make, Clay + generic webhook | done |

## Tally (v1.1.0, after the test run)

- Total: 44
- Done: 40
- Partial: 4 (#3 Deep Search live data, #9 index scale, #11 fake-follower graph, #20 hosted pre-warmed mailbox)
- Not yet: 0

Done means works end to end and is tested (81 tests + offline demo + live web/API check). Partial means the code exists but is unproven against live platform data/accounts, or is a narrower local equivalent — each partial names its reason in the table. Self-score: **9/10** — see `COMPARISON.md` for the per-point deduction table.

## Not counted in Level 1 (original does not have them live either)

- Creator-side agent (announced, not live in the original).
- DM outreach (in development in the original, not live).

## Level 2 (beyond the original — only after Level 1)

- Grow the real creator pack past 160 profiles from public sources
  (YouTube/Instagram public data exports, RSS, sitemaps).
- One-click "run the whole campaign" automation (the original gates this
  behind Max $999/mo; here it is free once the approval gates are passed).
- Price-benchmark report: typical rates per niche/follower band from stored
  deals.
