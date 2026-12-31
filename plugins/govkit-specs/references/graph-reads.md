# Reading test results and linked problems from the graph

> From a skill folder: `../../references/graph-reads.md`.

When a Product Definition Graph is connected, it can say which scenarios of a feature pass and which
customer problems each scenario serves. This is the one set of rules for showing that. It is optional:
with no graph connected, do the work as usual and say nothing about results. If the person asks for
them, say no graph is connected and that you can't tell which scenarios pass.

## What to read

The graph's read tools change nothing. Use them; never a write tool.

| Need | Tool | Match on |
|---|---|---|
| Is the feature there, and at which version | `get_feature` with `feature_id` | `repository`, `baseline_tag`, `commit`, `path` |
| The result of each scenario and criterion | `get_verification` with `feature_id`, `repository`, `baseline_tag` | `items[].id`, `items[].status`, `counts` |
| The problems each scenario serves | `get_coverage` with `repository`, `baseline_tag` | `items[].scenario_id`, `items[].problems` |

- **`feature_id` is the package's folder name** (`receipts` for `features/receipts/`), never its tracker
  key. A scenario is `<folder>#scenario:<slug>`. Match on those exactly, never on a title.
- **Take the repository and baseline from the first answer** and pass both to the other two, so all three
  describe one version.
- **Read every page.** `total` says how many items there are. Part of a list is not the list.
- **The same feature ID in two repositories** answers `REPOSITORY_REQUIRED` and lists them. Ask which
  one. Don't choose by name or by which looks more likely.

## Is this copy the version that was tested?

Results belong to the tagged version, not to the text in front of you. Compare them, using the `commit`
and `path` from `get_feature`:

```bash
git diff --quiet <commit> -- <path>
```

| Outcome | This copy is | Show results as |
|---|---|---|
| Exit 0, and no new `.feature` file in the folder | `same` | Current |
| Exit 1, or a new `.feature` file | `changed` | What passed at that tag, before the change |
| Anything else, such as an unknown commit, or a draft pasted with no repository | `unknown` | What passed at that tag; not confirmed for this copy |

An old pass never covers new text, even when only one scenario looks different: a shared `Background` or
`Rule` can change what the others test.

## What each status means

| Status | Say |
|---|---|
| `passed` | Passes |
| `failed`, `error` | Fails, or the run had an error |
| `skipped` | Skipped; not a pass |
| `unverified` | No result yet; not a pass and not a failure |
| `stale` | Out of date: only an earlier version was tested |

Three things look like "no result" and are not:

- **`FEATURE_NOT_FOUND`, or a scenario with no matching item:** "not found in the graph". It may be new or
  not indexed yet. Don't call it untested.
- **A read that failed or timed out:** "could not be read", with the reason. Don't fill in an answer.
- **No graph connected:** no statement about results at all.

An empty `problems` list means the scenario isn't linked to a problem. That is a question for Product,
not a defect. Don't suggest a link from similar wording.

## What results never do

Results sit beside the work and change none of it. They don't raise or lower a score, clear a blocker,
choose a release tag, or approve anything. A feature whose scenarios all pass can still be badly
specified. Name the repository, the baseline and when you read it wherever you show results.
