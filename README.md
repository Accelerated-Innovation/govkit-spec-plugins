# GovKit specification skills

Turn a brief into a set of Rules, examples and constraints that Product, QA and Engineering can review together. This Claude Code plugin includes ten skills. You can start with a plain brief or an existing feature folder, without a tracker, a private plugin or a decision service.

## Install

Use Claude Code with Git. The public marketplace contains one plugin. If another
plugin already supplies these workflows, [review the transition](docs/migration.md)
before installing.

```bash
claude plugin marketplace add https://github.com/Accelerated-Innovation/govkit-spec-plugins.git
claude plugin install govkit-specs@govkit-specs --scope user
claude plugin list --json
```

Start a fresh Claude Code session in a project of your choice. Try this request with no project writes.

```text
/govkit-specs:govkit-feature-create Draft Rules and examples for a customer cancelling an order before it ships. Keep the draft in chat. Leave the shipping race as a question for review.
```

See the [order cancellation walkthrough](docs/cancel-order.md), [skill directory](plugins/govkit-specs/README.md) and [command migration guide](docs/migration.md).

## What to bring

- **Start from an idea.** Describe the user, desired outcome and any rules you know. Review open questions in chat. Discovery findings are optional.
- **Continue existing work.** Supply the draft, repository or artifacts the chosen skill needs. Readiness uses a reviewed package. Metrics reflect only the events present.
- **Hand over a recorded decision.** Bring the contract, decision ID, validation package and bound repositories. Only a current matching response can confirm authority. Without the service the handoff stays a draft. Local readiness and external product approval are separate decisions.

## Script dependencies

Drafting in chat needs no Python environment. To run the Python helpers, use Python 3.11 or newer. From a checkout of this repository at your installed release, prepare an environment and activate it before starting Claude Code.

```bash
git clone --branch v1.0.0 https://github.com/Accelerated-Innovation/govkit-spec-plugins.git
cd govkit-spec-plugins
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r plugins/govkit-specs/requirements.txt
```

For a formal baseline, use Git and the [GovKit CLI](https://github.com/Accelerated-Innovation/governed-ai-delivery)
with its baseline extra (`python -m pip install 'govkit[baseline]'`) to verify
contract consistency. Ordinary authoring does not require the CLI.

The journey viewer ships prebuilt. It renders offline. Node.js 22 or newer is needed only for rebuilding and testing the viewer.

## Validate the checkout

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
python evals/run_evals.py --list
python evals/run_routing.py --split all
npm --prefix viewers/journey ci --ignore-scripts
npm --prefix viewers/journey test
npm --prefix viewers/journey run check-bundle
```

These checks do not call a model. See [evaluation and review](evals/README.md) for how to inspect individual cases and test an installed copy.

See [Contributing](CONTRIBUTING.md) and the [MIT license](LICENSE). The [offline evaluation contract](plugins/govkit-specs/references/evaluation-v2/README.md) includes its Apache license. The [viewer notices](plugins/govkit-specs/skills/govkit-map-render/scripts/assets/THIRD_PARTY_NOTICES.txt) cover bundled third-party code.
