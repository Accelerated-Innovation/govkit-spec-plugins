# Development handoff

**Produces:** the one document Development starts from once a validation decision has
approved a commitment. An accountable person records GO separately. On explicit request, a draft
may index a proposed selection while the decision is pending. It grants no authority.

**Path in the spec repo:** `validation/<opportunity>/development-handoff.md`, next to the
evidence base, viability brief and commitment package for the same opportunity. Feature
packages stay under `features/`.

It is an index, not a copy. The approved behavior lives in the feature packages, the
selection and open questions in the commitment package, and the findings in the evidence base.
The handoff points to each of them and adds only what none of them holds: what changed during
validation, and what Development must hold to while building.

Like baseline mode, it changes nothing about what was approved. A gap found while writing it is
a proposed change, raised as baseline mode raises one, never an edit here.

## Output template

```markdown
# Development handoff — <opportunity>
**Status:** <draft — awaiting decision | draft — decision not confirmed | approved — not yet authorized | approved baseline handed over | withdrawn — do not build>

## Decision
**Recorded decision:** <the commitment id alone, exactly as in commitment.json | awaiting decision>
**Authorization:** <per repository, as get_commitment says: <owner/name> authorized since <time> | <owner/name> not yet authorized — <code>, missing <identifiers> | not read back — <why, including no decision recorded> | withdrawn — COMMITMENT_INVALIDATED>
**Approved package:** <the commitment package, by filename>
**Immutable source revision:** <the full commit SHA the package binds; copied exactly>

## Final Build Spec
| Part | Where it is |
|---|---|
| Feature packages | <features/<folder>/ for each package the contract selects; prefix the repository when there is more than one> |
| Design | <path | not yet supplied> |
| Architecture | <path | not yet supplied> |
| Non-functional requirements | <path to each package's NFR file | not yet supplied> |
| Security and privacy | <path | not yet supplied> |

## Changes since the Preliminary Build Spec
| Change | Why | Evidence |
|---|---|---|
| <what validation changed: behavior dropped, narrowed, added, or a design decision reversed> | <reason> | <evidence base E numbers> |

## Evaluation criteria and guardrails
<For AI behavior: the dimensions, thresholds and safety cases Development must meet, each
with its source. A threshold nobody agreed stays unknown and is listed here as unknown.
"No runtime AI in scope" when there is none.>

## Architecture and data constraints
<Constraints the feasibility work established, each citing its evidence base E number.>

## Carried open questions
<The commitment package's unresolved register items still open, by Q number, with
"blocking" marked. Do not restate them.>

## Owners
| Role | Accountable for |
|---|---|
| Product | <name or role> |
| Engineering | |
| Design | |
```

## The status

The status says what is known about the decision, and nothing more. It is the only line that can
read "approved", and it reads so only on what the engine returned. Use the words below exactly:
the format check refuses any other status, and one the Authorization line contradicts.

| What is known | Status |
|---|---|
| No `commitment.json` for the opportunity: no decision is recorded | draft — awaiting decision |
| A commitment id, but `get_commitment` could not be read for it (no graph connected, or the call failed) | draft — decision not confirmed |
| `get_commitment` returns the commitment, and at least one repository does not authorize work yet | approved — not yet authorized |
| `get_commitment` says every repository it binds authorizes work | approved baseline handed over |
| A handoff exists, and `get_commitment` says the commitment is invalidated | withdrawn — do not build |

Never write a new handoff from a commitment the engine reports as invalidated or superseded. For a
superseded one, read its successor, in `commitments/<opportunity>-<n>/` for baseline tag `<n>`, and
write the handoff again from that.

An offline draft with an ID means the current decision could not be verified.
Do not promote it on a cached response. For a live read, match the exact ID,
opportunity, contract digest, repository set, tags and revisions before using
the table. Report each repository separately. Stop on a conflicting binding,
missing repository or inconsistent answer. A superseded response does not
itself identify the new approval. Obtain the replacement package and verify it
from the start. For multiple sources list each repository's full revision.

## Where each part comes from

| Part | Source |
|---|---|
| Recorded decision | `commitment.json` in the folder for the bound baseline: `commitments/<opportunity>-<n>/` for a replacement, otherwise `commitments/<opportunity>/`. Copied exactly |
| Authorization | `get_commitment` for that id, per repository, as returned |
| Approved package, revision | `validation/<opportunity>/commitment-package.md`, its Bindings; the revision copied exactly |
| Feature packages | The contract's `selected_behavior`: each distinct package folder under `features/` |
| Non-functional requirements | Each selected package's `nfrs.md` |
| Design, architecture, security | A path the person names; otherwise "not yet supplied" |
| Changes since the Preliminary Build Spec | The package's exclusions and the evidence base's findings, by `E` number; nothing else |
| Evaluation criteria and guardrails | `validation/<opportunity>/eval_criteria.yaml` and `conformance.md`, and each selected package's `eval_criteria.yaml`, when present; else the eval stub. "No runtime AI in scope" only when the package, the evidence base or the person says so. Otherwise "not yet supplied": a missing file doesn't mean there is no AI |
| Architecture and data constraints | Feasibility findings in the evidence base, by `E` number; "none recorded" when there are none |
| Carried open questions | The contract's `unresolved_questions`, by `Q` number, with blocking marked |
| Owners | The person. A role nobody has named stays blank |

## Filling it in

- **Reserve approved status for a recorded GO.** An explicitly requested pre-decision draft reads
  "draft — awaiting decision", and nothing in it implies approval. A NO-GO or REVISE has no
  handoff.
- **Point, never restate.** A Rule, a scenario, a finding or an open question appears here as a
  path or a number. A paraphrase is a second copy that drifts.
- **Unknown stays unknown.** A design, architecture or security part that nobody has supplied
  reads "not yet supplied". Do not write one to fill the row.
- **Changes since the Preliminary Build Spec are the point.** List only what the package or the
  evidence base records. A difference someone remembers but nobody recorded is named back to them
  as unconfirmed, to record first; it is not added here, and no reason is guessed. If validation
  changed nothing, say so in one line; that is a finding too.
- **Name packages by folder,** `features/<folder>/`, as the commitment package, the contract and
  the engine do.
