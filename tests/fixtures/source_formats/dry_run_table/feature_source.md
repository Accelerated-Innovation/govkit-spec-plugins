# Setup Blueprint — Handover

The register below is written as a table, a synthetic example of an earlier format. It
ingested as 0 open questions, and `(none)` under Consumes became an artifact called "none".

| | |
|---|---|
| **Key** | DEMO-BP-handover |
| **Source** | none (synthetic example) |
| **Status** | Draft 0 — not yet refined |

## Functional scope

- When a Blueprint is completed, produces a discovery-session brief for the facilitation team.

## Out of scope

- (none)

## Produces

- discovery-session-brief
- connector-request

## Consumes

- (none)

## Open questions and gaps

| ID | Blocking | Question | Why it matters | Settled by |
|---|---|---|---|---|
| U1 | Yes | Where does the brief go — the portal, email, or the engine? | Changes where contact data travels | Decision from Product / Engineering |
| U2 | No | Skip a request for a source that is already connected? | Needs an engine status read | Engine ingestion-status read |
