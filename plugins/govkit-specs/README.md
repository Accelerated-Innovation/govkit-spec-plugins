# GovKit specification skills

Install from Claude Code with `/plugin install govkit-specs --marketplace Accelerated-Innovation/govkit-spec-plugins`
or use the [terminal instructions](https://github.com/Accelerated-Innovation/govkit-spec-plugins#install).

Run a command from a Claude Code project session. Select the action you need. An epic is optional, and drafting or reviewing a package never authorizes a release.

| Skill | What it produces |
|---|---|
| [`/govkit-specs:govkit-epic-create`](skills/govkit-epic-create/SKILL.md) | Optional epic in `epics/<key>/epic.md`, with shared constraints and `epic_eval_criteria.yaml` when applicable. |
| [`/govkit-specs:govkit-agent-contract`](skills/govkit-agent-contract/SKILL.md) | Agent tools, confirmations, guardrails, escalation and checkpoints in `<agent-id>.agent-contract.md`. |
| [`/govkit-specs:govkit-feature-create`](skills/govkit-feature-create/SKILL.md) | Draft Rules, Gherkin, constraints and evaluation criteria, or reproduce an approved baseline exactly. |
| [`/govkit-specs:govkit-feature-refine`](skills/govkit-feature-refine/SKILL.md) | Review draft quality with Product, QA and Engineering. Return open questions or a proposed change to committed behavior. |
| [`/govkit-specs:govkit-workflow-create`](skills/govkit-workflow-create/SKILL.md) | Author `workflow.json` with actors, transitions and references to canonical behavior. |
| [`/govkit-specs:govkit-feature-slice`](skills/govkit-feature-slice/SKILL.md) | Recommend release scope, prerequisites and optional complexity scores. Record confirmed release tags. |
| [`/govkit-specs:govkit-map-render`](skills/govkit-map-render/SKILL.md) | Render dependency and journey views, with advisory assessments from the owning skills. |
| [`/govkit-specs:govkit-feature-readiness`](skills/govkit-feature-readiness/SKILL.md) | Report whether a reviewed repository package is ready to build from and, separately, whether its recorded approval still holds. |
| [`/govkit-specs:govkit-synthetic-data`](skills/govkit-synthetic-data/SKILL.md) | Generate reproducible fixtures with a seeded generator and coverage manifest. |
| [`/govkit-specs:govkit-metrics-emit`](skills/govkit-metrics-emit/SKILL.md) | Emit delivery events and completeness diagnostics as NDJSON. |

## Runtime resources

The [requirements file](requirements.txt) lists Python dependencies for the packaged scripts. Run helpers from the installed skill directory and pass an explicit project or output path. Keep customer data outside the plugin cache.

For tracker actions, confirm the exact destination and text before each write. If the service is unavailable, offer copy-ready text. A local assessment does not establish external approval.
