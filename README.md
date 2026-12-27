# GovKit specification skills

Turn a brief into a set of Rules, examples and constraints that Product, QA and Engineering can review together. This Claude Code plugin includes ten skills. You can start with a plain brief or an existing feature folder, without a tracker, a private plugin or a decision service.

**Preparation branch** · This candidate is for validation. The default branch does not yet distribute the plugin. Use a separate Claude Code profile for the trial if another installation already provides these skills.

## Try the candidate

Clone the preparation branch and keep the directory available as the local marketplace source.

```bash
git clone --single-branch --branch prepare/spec-skills https://github.com/Accelerated-Innovation/govkit-spec-plugins.git
cd govkit-spec-plugins
claude plugin validate . --strict
claude plugin validate plugins/govkit-specs --strict
claude plugin marketplace add "$PWD"
claude plugin install govkit-specs@govkit-specs --scope user
claude plugin list --json
```

Start a fresh Claude Code session in a project of your choice. Try this request with no project writes.

```text
/govkit-specs:govkit-feature-create Draft Rules and examples for a customer cancelling an order before it ships. Keep the draft in chat. Leave the shipping race as a question for review.
```

See the [order cancellation walkthrough](docs/cancel-order.md), [skill directory](plugins/govkit-specs/README.md) and [command migration guide](docs/migration.md).

## Script dependencies

Drafting in chat needs no Python environment. To run the Python helpers, use Python 3.11 or newer. From this checkout, prepare an environment and activate it before starting Claude Code.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r plugins/govkit-specs/requirements.txt
```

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

These checks do not call a model. See [evaluation and review](evals/README.md) for how to inspect individual cases and test an installed copy. For a candidate refresh, update the checkout to the reviewed revision, refresh the marketplace and explicitly update the installed plugin. Verify its version and open a new session.

See [Contributing](CONTRIBUTING.md) and the [MIT license](LICENSE). The [offline evaluation contract](plugins/govkit-specs/references/evaluation-v2/README.md) includes its Apache license. The [viewer notices](plugins/govkit-specs/skills/govkit-map-render/scripts/assets/THIRD_PARTY_NOTICES.txt) cover bundled third-party code.
