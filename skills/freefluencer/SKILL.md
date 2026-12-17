# Freefluencer Skill

Use Freefluencer to run influencer campaigns: find creators, vet them,
email them, negotiate, contract, track and pay them — free and local.

## Commands (run from the repo root)

- `python -m freefluencer search "<brief>"` — ranked creator search.
- `python -m freefluencer seed --pack real` — 160 real public creators.
- `python -m freefluencer brief "<name>" --pdf brief.pdf` — campaign from a PDF brief.
- `python -m freefluencer bulk-send <deal-ids...> --approval <id>` — send invitations to a shortlist at once.
- `python -m freefluencer share-list <creator-ids...> --name "Shortlist"` — shareable list link.
- `python -m freefluencer integrate slack <webhook-url>` — native Slack / n8n / Make / Clay connector.
- `python -m freefluencer esign <contract-id> --provider docusign` — send a contract for e-signature.
- `python -m freefluencer payout-live <payout-id>` — send an approved payout via PayPal (BYOK).
- `python -m freefluencer warmup` — mailbox warm-up ramp.
- `python -m freefluencer refresh --file updates.json` — refresh the index with updated public metrics.
- `python -m freefluencer lookalike <creator-id>` — similar creators.
- `python -m freefluencer vet <creator-id>` — audience + fake-follower reports.
- `python -m freefluencer email <creator-id>` — public business email lookup.
- `python -m freefluencer campaign "<name>" --brief "<brief>"` — new campaign.
- `python -m freefluencer personas <campaign-id> --brief "<brief>"` — personas.
- `python -m freefluencer shortlist <campaign-id> --brief "<brief>"` — shortlist.
- `python -m freefluencer deal <campaign-id> <creator-id> --target-price 250` — add a deal.
- `python -m freefluencer outreach <deal-id>` — draft the invitation (not sent).
- `python -m freefluencer approve <approval-id>` — approve a send, follow-up, price, contract or payout.
- `python -m freefluencer send <thread-id> --approval <id>` — send the invitation.
- `python -m freefluencer reply <thread-id> --text "..."` — record a creator reply.
- `python -m freefluencer negotiate <deal-id> --reply-text "..." --target-price 250` — extract the quote, draft a counter.
- `python -m freefluencer contract <deal-id>` — generate the contract.
- `python -m freefluencer sign <contract-id> brand|creator` — record a signature.
- `python -m freefluencer track <deal-id> --url ... --views N --likes N` — track a post.
- `python -m freefluencer report <campaign-id>` — performance + cost report.
- `python -m freefluencer payout <deal-id> --amount 300` — request a payout (ledger only).
- `python -m freefluencer mcp` — MCP server on stdio (24 tools).
- `python -m freefluencer web` — local dashboard at http://127.0.0.1:8765/

## Rules

- Nothing is ever sent, priced, contracted or paid without an approval.
- Follow-ups stop when a creator replies, declines or unsubscribes; the third
  unanswered follow-up waits for your review.
- Fake-follower checks are not available on X. Deep Search is not available
  on X. Outreach is email only.
- The local creator index is seeded with 60 sample creators, or 160 real
  public creators with `seed --pack real`; grow it with
  `python -m freefluencer index import --file creators.csv`.
