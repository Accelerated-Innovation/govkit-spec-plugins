# Spec repo state: receipt export, after the validation decision

Synthetic fixture. The repository is `acme/billing-app`, checked out at main. Only the files that
matter here are shown. For these simulated examples the full selection, tag, package
files and canonical digests have already been checked at the listed revision. A
successful simulated read matches the ID, opportunity, digest and all bindings
unless the case explicitly says otherwise. Shortened digests are for display only.

## features/

```
features/receipt-export/feature_source.md
features/receipt-export/acceptance.feature
features/receipt-export/nfrs.md
```

`acceptance.feature` holds `@rule:admins-export-own-account` with
`@scenario:own-account-export` and `@scenario:other-account-export-denied`, and also
`@scenario:scheduled-export`, which nobody selected.

## validation/receipt-export/

**evidence-base.md** (excerpt)

| # | Finding |
|---|---|
| E2 | 11 of 14 account admins interviewed export receipts by hand every month |
| E4 | Admins asked that an export never include another account's receipts |
| E7 | The scheduled export in the prototype was used by 1 of 9 testers |

Contradicting evidence: none recorded. Unverified claims: U1, that a year's receipts export
within 30 seconds.

**viability-brief.md** (excerpt)

```
Recommendation:        GO
Next:                  Development handoff
```

**commitment-package.md** (excerpt)

```
# Commitment package — receipt-export
**State:** prepared — not approved
**Commitment readiness:** ready

## Bindings
**Problem:** prob-5d2e8a17c39f0b64
**Decision thread:** thread-91b3c7e0d4a5f826
**Opportunity ref:** prob-5d2e8a17c39f0b64
**Evidence:** validation/receipt-export/evidence-base.md
**Repository:** acme/billing-app
**Baseline tag:** baseline/receipt-export/1
**Immutable source revision:** 9e4b1c07d2a35f86e1b0c4d7a92f3e58b6d01c4a
**Indexed:** yes — the graph holds the tag at this commit and every selected scenario, read 2026-12-17

## Selected Rules
- receipt-export#rule:admins-export-own-account

## Selected scenarios
- receipt-export#scenario:own-account-export
- receipt-export#scenario:other-account-export-denied

## Exclusions and reasons
| Excluded | Reason |
|---|---|
| receipt-export#scenario:scheduled-export | Used by 1 of 9 testers (E7); not selected for the MVP |

## Unresolved register
| # | Open question | Blocking? | Why | What would settle it |
|---|---|---|---|---|
| Q1 | Do exports include voided receipts? | Not blocking | Either answer fits the selected Rule | The finance lead's call |
```

There is no `eval_criteria.yaml`, `conformance.md` or eval stub in the folder. The feature has no
runtime AI. No design, architecture or security document has been supplied.

## commitments/receipt-export/

**contract.json** (digests produced by GovKit, shortened here)

```json
{
  "version": 1,
  "commitment_key": "receipt-export",
  "opportunity": {
    "opportunity_ref": "prob-5d2e8a17c39f0b64",
    "decision_thread_ref": "thread-91b3c7e0d4a5f826",
    "outcome": "An account admin gets a year's receipts for their own account without exporting them by hand."
  },
  "sources": [
    {"source_key": "billing-app", "repository": "acme/billing-app",
     "revision": "9e4b1c07d2a35f86e1b0c4d7a92f3e58b6d01c4a", "path": "features", "kind": "repository"}
  ],
  "selected_behavior": [
    {"ref": "billing-app/receipt-export#rule:admins-export-own-account", "kind": "rule", "id_source": "tag", "content_digest": "sha256:1f0c…"},
    {"ref": "billing-app/receipt-export#scenario:own-account-export", "kind": "scenario", "id_source": "tag", "content_digest": "sha256:8a2e…"},
    {"ref": "billing-app/receipt-export#scenario:other-account-export-denied", "kind": "scenario", "id_source": "tag", "content_digest": "sha256:c47d…"}
  ],
  "exclusions": [
    {"ref": "billing-app/receipt-export#scenario:scheduled-export", "reason": "Used by 1 of 9 testers; not selected for the MVP"}
  ],
  "evidence": [],
  "unresolved_questions": [
    {"id": "Q1", "question": "Do exports include voided receipts?", "blocks_commitment": false}
  ]
}
```

**commitment.json**

```json
{"commitment_id": "cmt-7c41e2a9-0b5d-4f63-9e18-2d6a0c3b8f47"}
```
