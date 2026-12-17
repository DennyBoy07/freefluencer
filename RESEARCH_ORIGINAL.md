# RESEARCH_ORIGINAL.md — hiCreator (the original)

Researched 17 Dec 2026. All facts below are from the original's own pages and
independent reviews. Nothing here is copied from hiCreator's code — no code,
bundle or app of the original was used; this is public-surface research only.

## What the original is

- **Product:** hiCreator — an AI influencer-marketing agent / workspace.
  Paste a product link or write a brief and it finds creators, does outreach,
  negotiates rates, generates contracts, manages samples and content approval,
  tracks results and pays creators.
- **Company:** Superlinear Technology Pte. Ltd. (Singapore). Founder: Colin
  (Beichuan) Yu. Creator search grew out of its earlier product, Lessie.
- **Website:** hicreator.ai — web app, Chrome extension, REST API, remote MCP
  server (`https://mcp.hicreator.ai/mcp`), Agent Skills.
- **Launch:** Product Hunt, 3 Dec 2026 — **#1 Product of the Day, 485 points,
  381 comments**, #1 for December 2026 so far (ahead of Bond's 443).
  Verified via HuntMonitor and the Product Hunt leaderboard, 17 Dec 2026.
- **Growth (vendor's own figures):** 5,000+ sign-ups since September 2026;
  several companies signed. Creator index: **60M+ profiles** (earlier materials
  say 50M+). These are the vendor's own published figures, not independently
  audited.
- **Platforms covered:** Instagram, TikTok, YouTube, X.

## Pricing (checked 25 Nov – 16 Dec 2026, pricing page + reviews)

Credit-based. Credits never expire; viewing results costs nothing; failed runs
are not charged. Most new accounts get **100 free credits** on sign-up
(except accounts whose first visit was a free tool page).

| Plan | Monthly | Annual (per month) | Credits/month | Seats | Notes |
| --- | --- | --- | --- | --- | --- |
| Light | $19 | $16.15 | 800 | 1 | |
| Plus | $59 | $50.15 | 3,000 | 1 | |
| Pro | $199 | $169.15 | 12,000 | 10 | |
| Max | $999 | $849.15 | 75,000 | 50 | End-to-end campaign automation |

Per-action credit costs (published): AI Flash search 1 credit per 2 creators;
Deep Search 1 credit per creator (not available on X; X AI search 2 credits per
creator); creator/email lookup 0.5 credits per valid creator link; audience
analysis 40 credits; fake-follower check 30 credits; end-to-end automation
25 credits per creator (model costs for email, contracts and reviews not yet
included). Bulk email: 100 free emails/day, then 0.1 credits per email, cap
2,500 emails per mailbox per day. Paid in USD via Stripe, WeChat Pay or
Alipay. Payouts are funded separately from credits, in USD.

## Feature evidence (source beside each feature)

Sources used: [O] = hiCreator's own blog "What Is hiCreator?"
(https://hicreator.ai/blog/what-is-hicreator, read 17 Dec 2026);
[A] = aiagentslist.io hiCreator page (read 17 Dec 2026);
[R] = independent reviews (aicoreupdates.com, theaitreehouse.com,
marketingaispace.com, digitalmarketingsupermarket.com, happyvalley.dev,
hackrlife.com — all Dec 2026).

### Discovery
- Natural-language AI creator search from a one-sentence description, filterable
  by country, followers, engagement — IG/TT/YT/X. [O][A][R]
- Flash search (fast) vs Deep Search (live data); Deep Search NOT available on
  X. [A][R]
- Lookalike / similar-creator search from one profile. [O][A][R]
- Thumbnail-style search (upload a reference thumbnail), keyword post search,
  hashtag post search (hashtags IG/TT only). [O]
- Competitor analysis: enter a competitor website or brief, find creators and
  posts linked to that competitor — IG/TT/YT. [O][A]
- Creator index of 60M+ public profiles. [O] (50M+ in earlier materials [R])

### Vetting
- Audience report: gender, age, top 10 countries/regions. [O][A][R]
- Fake-follower check: share of real people / influencer accounts / suspicious
  accounts — IG/TT/YT only, NOT X. On IG/TT it analyses follower accounts;
  YouTube has no public follower list, so it analyses commenters. [O][A]
- Average AND median views shown per creator (to spot one viral post skewing
  the average). [O]

### Contact
- Bulk public business-email lookup: up to 500 profile links at once. [O][A]
- Reverse email lookup: find a creator from an email address. [A]

### Brief & personas
- Campaign project from a product link, a written brief, or an uploaded PDF
  brief. [A]
- AI turns the brief into creator personas, with sample creators; you mark each
  sample Match / Not a match to refine recommendations. [R]

### Lists
- Save creators to favourite/shortlist lists; share a list link with colleagues
  to choose together. [O][A]

### Outreach
- Connect your own mailbox, or use a pre-warmed hiCreator mailbox. [A][R]
- AI drafts a personalised first email per creator (personalised opener). [A]
- Bulk send: 100 free emails/day, then 0.1 credits/email, cap 2,500/mailbox/day.
  [A]
- Automatic follow-ups in the same thread, timed to the creator's local working
  hours and local holidays; stops when the creator replies, declines or
  unsubscribes; after two unanswered follow-ups the next one waits for your
  review. [A][O]
- Outreach is email only; DM outreach is in development (not live). [A][O]

### Negotiation
- Extracts the fee, payment schedule, deliverables and usage terms from a
  creator's reply; drafts the next negotiation email toward your target price.
  Every price is reviewed before sending; follow-ups never offer a new price on
  their own. [A][O]

### Contracts & fulfilment
- Contract generated from a template, filled from the agreed fee, deliverables,
  payment schedule and content rights; editable before sending; you can use your
  own agreement instead; signature tracking for both parties. [A][O]
- Sample shipping management. [A][O]
- Script review and final video/content approval steps. [A][O]

### Tracking
- Post performance tracking: add up to 100 post links at once; follow views,
  engagement trends and comment sentiment. [O][A]

### Payouts
- Creator payouts (on request, per workspace) from a USD wallet funded by local
  bank transfer or SWIFT, to creator bank accounts or PayPal (same-currency
  USD, GBP, EUR); each payout needs workspace approval; estimated fees and
  exchange rate shown first; no platform fee on payouts. [A][R]

### Platform access
- Web app. [O]
- Chrome extension: creator data and contact details on the creator's
  Instagram/TikTok/YouTube/X profile page while browsing. [O][A]
- REST API (paid workspace, API key). [A]
- MCP server: 22 creator tools (+ up to 22 platform-mailbox tools) at
  mcp.hicreator.ai/mcp, for Claude Code, Codex, Cursor. Covers search, lookups
  and reports — NOT outreach, negotiation, contracts or payouts. [A][R]
- Agent Skills for Claude/Cursor/Codex. [O][A]

### Team
- Team seats: 1 (Plus), 10 (Pro), 50 (Max). [A][R]
- Team-shared de-duplication: colleagues do not email the same creator twice.
  [R]

### Billing
- Credit system: credits never expire, no annual contract; tools, remaining
  credits and seats stay available after a plan ends — only automation (Max)
  requires an active subscription. [O]
- End-to-end automation is Max-only and works only while the subscription is
  active. [O][A]

### Integrations
- Exports to Google Sheets; integrations with Slack, n8n, Make, Clay. [A]

## What the original does NOT have live yet (announced, not shipped)

- **Creator-side agent** (helps creators manage brand deals, quote rates,
  negotiate) — planned, not live. [O]
- **DM outreach** — in development, not live. [A][O]

These two are NOT counted in the Level 1 parity total, because the original
does not have them either. They are recorded here so they are not silently
dropped or wrongly claimed.

## Existing free clones — checked 17 Dec 2026

- **Archivev/hicreator-agent** (GitHub, MIT, 3 stars, created 9 Sep 2026):
  the OFFICIAL hiCreator MCP server + Agent Skill. It is a client for
  hiCreator's own paid API — it requires a hiCreator Developer API key
  (`hc_…`) and charges credits per operation. It is NOT a free clone of the
  product; it cannot work without a paid hiCreator workspace.
- **tigerless-labs/influencer-discovery** (GitHub, no licence, last push
  28 Oct 2026): a discovery-only pipeline (public-profile search + contact
  enrichment into a Google Sheet). Discovery only — no outreach, negotiation,
  contracts, tracking or payouts.
- No free, full hiCreator clone exists. The gap is real.

## Honest feasibility note (written before building)

- The workflow (discovery → vetting → outreach → negotiation → contract →
  tracking → payout) is all public-surface software and is replicable.
- The 60M-creator index is a proprietary data moat and cannot be matched at
  scale by a free clone. The clone starts with a smaller, seeded public-source
  index plus a CSV/JSON import path so the user can grow it from public
  sources. Index scale is therefore the one feature that will stay partial.
- Live platform data (Deep Search), live follower-graph fake-follower
  analysis, real e-signatures and real money movement all need paid accounts
  or providers; the clone implements them as working local equivalents with
  BYOK/manual slots and marks them partial where the live proof is missing.
- The AI drafting/negotiation is a BYOK LLM slot (local template engine works
  offline; a real model key makes it smarter).
