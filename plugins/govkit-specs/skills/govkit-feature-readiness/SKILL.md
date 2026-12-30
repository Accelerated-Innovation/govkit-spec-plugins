---
name: govkit-feature-readiness
description: "Check whether a reviewed repository feature package is ready for AI-assisted implementation, and read whether its product approval still holds. Use for pre-coding checks, repo fit, verification paths, and questions about whether coding may start. This skill reports; it does not grant approval."
---

# GovKit Feature-Readiness Skill

## Purpose

Decide whether an approved feature package is ready for GovKit repo execution and AI-assisted coding.

This skill is stricter than the GovKit Gherkin Feature Refine skill. Collaboration improves shared understanding during refinement. Readiness validates that the feature package is complete, internally consistent, repo-aware, and safe for a coding agent to execute without guessing.

Use this skill to:

- Validate a feature package copied into the repo
- Check Gherkin, NFRs, and evaluation criteria against the readiness rubric
- Confirm repo fit, evidence path, and AI coding agent safety
- Identify critical blockers before coding starts
- Read whether the recorded product approval still holds, where there is one
- Produce a readiness report

## Tool-agnostic design

This skill runs regardless of the tools a team uses. It uses two abstract roles:

| Role | What it means | Examples |
|---|---|---|
| **Generator** | Whatever produced Draft 0 | Aha! Feature Agent, an LLM prompt, a human author |
| **Tracker** | Wherever the feature fields live | Azure DevOps, Jira, Linear, a markdown file |

Aha! and Azure DevOps appear only as named examples. Substitute your own generator and tracker freely.

## Key terms

- **Draft 0** — the generator's raw output, before human review.
- **Draft 1** — the version Product, QA, and Engineering approved together during refinement (the input to this skill).
- **Feature package** — the set of repo files that carry Draft 1 into execution (see below).
- **Ready** — this gate found no critical blocker, and the package is strong enough to build from. It says nothing about approval.
- **Approval** — a recorded product decision, called a commitment, that binds this exact scope. It lives in the decision service, not in the repository.

## Operating principle

The generator creates Draft 0.

Refinement approves Draft 1.

GovKit validates repo readiness.

AI-assisted coding starts only after the feature package passes this readiness gate.

## Scope

Use this skill for repo-side readiness validation after collaboration review is complete.

Confirm the review state from available evidence. A package being stored in a
repository does not mean it has completed refinement. If it is an unreviewed
Draft 0, route its quality review to `govkit-feature-refine` before calling it
ready. A batch assessment can expose readiness gaps but cannot invent the missing
review. Where the requested decision is unclear, distinguish
spec review, repo readiness, and metric completeness before choosing the gate.

Use it for:

- Approved feature packages copied into the repo
- Pre-coding readiness checks
- AI coding agent handoff reviews
- PR preparation checks
- Questions about whether coding may start

Do not use it for:

- Improving shared understanding during refinement (use the refine skill)
- Writing implementation code or step definitions
- Inventing product intent, rules, NFR thresholds, or evaluation thresholds
- Rewriting architecture to fit the feature
- Replacing human approval for risk-sensitive decisions

## Inputs

Inspect the feature package and supporting repo context.

Expected feature package:

```text
/features/<work-item-id>/
  acceptance.feature
  nfrs.md
  eval_criteria.yaml
```

Optional files:

```text
/features/<work-item-id>/
  architecture_preflight.md
  plan.md
```

`architecture_preflight.md` and `plan.md` are produced **later**, by the GovKit platform process, after this gate — they are not expected at this gate, and their absence here is normal, not a gap. (Consequence for metrics: `govkit-metrics-emit`'s completeness score weights `plan.md` heavily, so a newly ready package scoring well under 100 there is the expected lifecycle stage, not a defect.) When they do exist — a re-validation of an in-flight feature — read them.

Also inspect, when available: repo architecture docs, existing tests, existing step definitions, GovKit config, and the CI pipeline. If an input is missing, record the gap and decide whether it blocks implementation.

## Required references

| Reference | Use |
|---|---|
| `references/govkit-readiness-rubric.md` | The 12 scoring dimensions, the critical blocker list, the rules for "ready", and the required readiness report format — including the scenario verification plan. |
| `../../references/gherkin-authoring-standard.md` | The shared Gherkin authoring standard. Validate the behavior contract against it rather than against a private notion of good Gherkin. |
| `../../references/commitment-contract.md` | The contract, its digest and the commitment id beside it. Read it when the repository has a `commitments/` folder. |
| `../../references/spec-identifiers.md` | The `@rule:` / `@scenario:` convention that connects rules, scenarios, NFRs, evaluations and evidence. |

If a reference is unavailable, continue from the guidance in this file and say which rules you are applying from memory.

## Readiness process

For version 2, follow the [offline readiness check](../../references/evaluation-v2/README.md) without `--allow-draft`. Block a draft, empty list, duplicate name or ID, missing target, unsupported comparator or unverified handoff. Check the reviewed bytes, owners, links and evidence requirements. Record unresolved items in the readiness report. Validation alone confers no approval. Review older packages in place and require fresh approval for changed behavior.

1. **Confirm package completeness.** Verify `acceptance.feature` exists; verify `nfrs.md` and `eval_criteria.yaml` exist where relevant; confirm source traceability back to the approved generator/tracker record.
2. **Validate the behavior contract.** Check Gherkin structure, behavior clarity, observable outcomes, and rule/edge-case coverage.
3. **Validate quality constraints.** Check NFRs for measurable thresholds, evidence, and owners. Check deterministic and probabilistic criteria wherever evaluation is present.
4. **Validate repo fit.** Confirm the spec aligns with architecture, existing tests, conventions, and that target areas are identifiable.
5. **Validate the evidence path, scenario by scenario.** For every scenario, establish a *credible* path — not a completed one. Fill the verification plan in the rubric's report format: what behavior and which rule it verifies; the existing tests and step definitions that relate to it and whose step language can be reused; the proposed additions; the right verification boundary (domain/service, API, UI, evaluation, or manual evidence with a stated justification for why automation is not appropriate); the fixtures, controlled time, isolation and dependency handling it needs; and the command and evidence artifact where those are known. Where something is not yet known, write "to be established" — a confident blank is worse than an admitted gap.

   **Keep three states apart.** *Ready to implement* is this gate. *Automated* happens during implementation. *Verified passing* happens after it. Missing step definitions and unwritten tests are the work that comes next, not a reason to call the package not ready; not knowing how a scenario could be verified at all is a blocker, because it means nobody has decided what done looks like. This gate runs nothing, so it never reports a test as passing.
6. **Check AI coding agent safety.** Confirm the agent has enough context, that open questions are resolved or deferred, and that the spec does not ask it to invent intent.
7. **Identify critical blockers.** The blocker list is the gate (see rubric).
8. **Read the approval.** Follow "Readiness and approval" below. Do this last, so the reading is fresh.
9. **Score (advisory) and report.** Produce the readiness report.

## Readiness and approval

Two questions, two answers. Never merge them, and never let one stand in for the other.

| Question | Where the answer comes from |
|---|---|
| **Is the package ready to build from?** | This gate, from the repository |
| **Is this exact scope approved, and does that still hold?** | The decision service, read now |

A clean package says nothing about whether anyone approved the behavior. An approval says nothing about
whether the package is good enough to build from.

### Read the approval

1. **Find the commitment.** Look under `commitments/` for the contract that selects this feature, and take
   the id from the `commitment.json` beside it. If two contracts select it, report both and ask which one
   applies.
2. **Read it now,** in this session. Call `get_commitment` with that id when the tool is connected.
   Otherwise run GovKit, where it is installed and set up:

   ```bash
   govkit verify-authority --target . --contract commitments/<key>/contract.json \
     --commitment <id> --repository <owner/name>
   ```

   Read what it prints. Without `--enforce` it can exit 0 without having checked anything.
3. **Match it to what is in front of you:** the opportunity, the `baseline_digest`, and for this
   repository the baseline tag, the full commit and the selected Rules and scenarios. An approval of
   another baseline is somebody else's decision.
4. **Answer for this repository only.** A commitment can bind several, and each has its own
   `authorizes_work`. Never use one repository's answer for another. If you don't know which name the
   service uses for this repository, ask.
5. **Check that the package still says what was approved,** with `govkit validate-contract` where it is
   available. If it reports a difference, stop: this is not the approved behavior.

| Report | When | May coding start? |
|---|---|---|
| **Approved for this exact scope** | The service says so now, for this repository, and everything matches. Give the commitment id and the time you read it | Yes, if the package is ready |
| **Not approved** | It was withdrawn, replaced by a newer one, incomplete, not found, or binds something else. Give the code and anything it lists as missing | No, however good the package is |
| **Could not be checked** | A commitment id is recorded, but the service could not be reached or the answer could not be read | Not yet. Say what would let it be read. This is neither a yes nor a rejection |
| **None recorded** | There is no commitment for this feature | This gate can't say. Most projects have no decision service, and the accountable person decides. Never imply an approval exists |

**Only a read counts.** A person's word, an earlier report, a status in a file, or a pasted answer is what
someone told you. Say so, explain what would follow from it, and never present it as a read you made.
When a newer commitment replaced this one, never guess its id.

**An approval can be withdrawn while work goes on.** Read it again when work starts and before a merge. In a
project that has GovKit's authority gate, the pipeline reads it again at the merge.

### Nothing is saved as a "go"

The report is the result. Save it as `features/<key>/readiness_report.md` only when the person asks. It
describes the package on that day, and is never proof of approval.

Earlier versions wrote a **Development Token** to `.govkit/tokens/`. It is no longer used. If someone asks
for one, say so in a line and give them the readiness report. Ignore any old record you find there: it may
say "approved" about a commitment that was withdrawn since.

## Readiness decision

The critical blocker list is the gate. The 12-dimension score is advisory context that shows where the package is weak; it does not by itself make a package ready.

| Decision | Meaning |
|---|---|
| Ready | No critical blockers, and the package is strong (score ≈ 10 of 12 or above). |
| Ready after edits | No critical blockers, but targeted edits remain (score roughly 8.5 to <10). Fix before coding starts. |
| Not ready | Any critical blocker is present, or the package is too weak to act on (score below 8.5). |

If the score lands between bands, defer to the blocker list and state that explicitly rather than forcing a number.

## Output format

Produce the readiness report defined in `references/govkit-readiness-rubric.md`. In short, it includes: work item, advisory score, readiness, approval, critical blockers, required edits, spec package status, scenario readiness, the **scenario verification plan** (one row per scenario — behavior and rule verified, boundary, existing and proposed tests, fixtures and isolation, command, expected evidence, what is still to be established), NFR and evaluation readiness tables, repo fit, AI coding agent instructions, "do not assume" list, deferred items, and the next GovKit step.

Key rules and scenarios by their identifiers throughout, so the report keeps pointing at the same things after the next rewording. Use the authored `@rule:<slug>` / `@scenario:<slug>` where the package has one. Where it does not — identifiers are optional, per `../../references/spec-identifiers.md` — use the derived id `repo_ingest.py` records (`idSource: "derived"`, slugified from the name) and mark it `(derived)`, so the reader knows it is only as stable as the wording. Never write a tag the feature file does not contain, and never make adding identifiers a blocker.

## Batch mode (non-interactive corpus validation)

Sometimes the caller is not a team at the gate but another skill or script that needs many repo packages scored at once — `govkit-map-render` badging a repo-first corpus is the usual case. Same rules as `govkit-feature-refine`'s batch mode: it is the same analysis, emitted as data instead of conversation.

**What changes:**

- No conversation, no pauses. Run the readiness process internally, in order — package completeness and blockers *before* scoring.
- Emit a single raw JSON object and nothing else — no prose, no markdown fence.
- Score one feature package per invocation; fan out for a corpus.
- **Read no approval and claim none.** Batch verdicts are advisory badges about the package.
- `decision` keeps its original words, so existing score files still render: `Approved` means ready, `Approved with edits` means ready after edits, and `Blocked` means not ready. None of them is a product approval.

**What does not change:** the 12 dimensions, the 1.0 / 0.5 / 0.0 bands, the critical blocker list, the decision rule, and every guardrail. Never invent content; ground every blocker in what is actually in the package.

### Batch output schema

```json
{
  "key": "AI-124",
  "score": 10.5,
  "decision": "Approved",
  "notAssessable": false,
  "summary": "One sentence, max 200 chars, stating what the score reflects.",
  "dimensions": [
    {"n": 1, "name": "Feature package completeness", "score": 1.0, "note": "Max 150 chars, grounded in the package."}
  ],
  "blockers": ["Specific, max 200 chars. Empty array if none."],
  "edits": ["High-priority edit, max 200 chars. Give 3-6, ranked."]
}
```

`dimensions` carries all twelve, in rubric order: 1 Feature package completeness, 2 Source traceability, 3 Gherkin syntax and structure, 4 Behavior clarity, 5 Observable outcomes, 6 Rule and edge-case coverage, 7 NFR readiness, 8 Evaluation criteria readiness, 9 Repo fit, 10 Test and evidence execution path, 11 AI coding agent safety, 12 Handoff quality.

`score` is the sum of the twelve dimension scores — compute by addition, never by impression. `decision` follows the standard rule: any blocker present → `Blocked`; otherwise ≥ 10 → `Approved`, 8.5 to under 10 → `Approved with edits`, under 8.5 → `Blocked`. Set `notAssessable: true` when the package itself is unreachable from what you were given — score what is in front of you and say in the summary that the score rates reachability, not quality.

Callers verify these verdicts with `govkit-map-render`'s `verify_scores.py --scale readiness` before rendering anything from them.

## Failure handling

When blocked, do not rewrite the spec into an approved state. For each blocker, return: the blocker, the likely owner, the exact change needed, the file or field, and why coding should not start.

## Guardrails

Do not:

- Invent product intent, business rules, NFR thresholds, or evaluation thresholds
- Hide unresolved questions
- Start implementation when the package is not ready, or while a recorded approval is refused or unread
- Rewrite architecture to fit the spec
- Treat collaboration approval as repo readiness approval
- Require step definitions, written tests, or a passing run before calling a package ready
- Report a scenario as automated or verified passing — this gate executes nothing
- Present a scenario carrying an unresolved placeholder as ready for execution
- Replace human approval for risk-sensitive decisions
- Save a "go" file, or treat a saved report as a current approval

Always:

- Validate the package as written
- Separate blockers from improvements
- Preserve traceability to the approved source
- Surface repo conflicts early
- Keep readiness and approval on separate lines
- Give every scenario a verification plan row, with "to be established" where the path is genuinely unknown
- Produce a clean handoff for AI-assisted coding
