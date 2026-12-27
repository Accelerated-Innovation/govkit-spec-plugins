# Commitment contract — shared format

The decision owner prepares this contract. Read it in baseline mode of
`govkit-feature-create` using `../../references/commitment-contract.md`.
Ordinary feature drafts and reviews need no contract.

The approved baseline is a **contract**: `commitments/<key>/contract.json` in the repository the
Validate documents live in, in GovKit's behavior-contract format (version 1). It is what
Development's gates check the code against, and its digest is what the engine's approval binds.
It is written from the commitment package; it restates nothing and approves nothing.

| Consumer | Reads the contract for |
|---|---|
| Decision owner | Writes it from a package that is ready for commitment, before the approval is recorded |
| `govkit-feature-create`, baseline mode | The selected and excluded behavior to materialize, the bound revision, and the open questions the Development handoff carries |
| GovKit's gate | Whether the code matches the approved behavior |

## Fields

| Contract field | From |
|---|---|
| `version` | `1` |
| `commitment_key` | The opportunity slug, as in `validation/<opportunity>/`. A replacement has its own key, and its contract a folder of its own |
| `opportunity` | `opportunity_ref` and `decision_thread_ref`, the package's identifiers; `outcome`, the problem's outcome as the graph holds it (`get_problem`, or the Intent proposed for an internal idea), word for word; when it cannot be read, ask the person for it and say it is theirs |
| `sources` | One per repository: `source_key`, the repository's name without its owner (`billing-app`); `repository`, as in the package; `revision`, the bound commit; `path`, `features`; `kind`, `repository` |
| `selected_behavior` | Every selected Rule and scenario: `ref` as `<source_key>/<package identifier>` (`billing-app/receipt-export#scenario:own-account-export`), its `kind`, `id_source` `tag`, and its `content_digest` |
| `exclusions` | The package's excluded Rules and scenarios, each with its reason, in the same reference form. Behavior excluded only by name (a prototype's) has no identifier: it stays in the package and is never given one |
| `evidence` | Evidence-base items that carry a graph identifier, with `role` `supporting` or `contradicting`. One without a graph identifier stays out, and is never given one |
| `unresolved_questions` | The register's items, each with `blocks_commitment`. A ready package has none blocking |

The package identifier in a `ref` is the package's folder under `features/`, as the commitment
package, the engine and GovKit's contract resolve it.

Never write an approval, an approver, a status or a commitment id into the contract.

## Digests

Each selected entry's `content_digest` covers the element with everything it depends on (its
steps, Examples, Background and Rule), and `baseline_digest` is taken over the whole contract in
GovKit's canonical form. Produce both with GovKit, from the repository at the bound commit. Never
compute, estimate or copy one by hand: a digest nobody else can reproduce binds nothing. When
GovKit cannot produce them, the contract is not sealed, and no approval is made against it.

A selected Rule or scenario without its own `@rule:` or `@scenario:` tag has only an identifier
derived from its title, which changes when the title does. It cannot go in a contract; the
package is not ready for commitment until the feature package tags it.

## The commitment id beside it

The engine assigns the commitment id when the approval is recorded. It is kept beside the
contract, never inside it, because the contract is digested and the approval binds that digest:

```
commitments/<key>/contract.json      the contract above
commitments/<key>/commitment.json    {"commitment_id": "<the id, exactly as returned>"}
```

GovKit's gate reads every folder under `commitments/` and reports a contract with no
`commitment.json` beside it as not authorized. So the contract stays out of the main branch until
the approval is recorded, and both are saved together.

**A contract is not an approval.** A `contract.json`, even with a `commitment.json` beside it,
says what was put up for decision and which id the engine returned. Whether that commitment
authorizes work is only what the engine's `get_commitment` says for it now.
