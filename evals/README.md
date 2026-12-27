# Evaluation and review

The Python tests cover local scripts and data contracts. Dry runs assemble inputs and check the catalog. They do not measure how well a model follows the instructions.

From the project root, use the development environment described in the main README.

```bash
python evals/run_evals.py --list
python evals/run_evals.py --skill govkit-feature-create
python evals/run_routing.py --split all
```

Each skill carries its cases in `evals/evals.json`. The metrics cases that need a working repository use a placeholder path. The offline check below creates a new synthetic Git repository in an empty output directory, runs the emitter and checks counts, completeness, attribution and privacy markers.

```bash
python evals/runtime_metrics.py --out "$(mktemp -d)/metrics"
```

To compare an installed candidate with the checkout, find its `installPath` in `claude plugin list --json` and run the following with that absolute path.

```bash
GOVKIT_TEST_PLUGIN=/path/to/installed/plugin python -m pytest -q tests/test_plugin_boundaries.py
```

Keep model-backed runs separate. They require the optional dependencies in `requirements-evals.txt`, explicit authorization, a model and a spending limit. Review inputs before using any execution option. Never include user repositories, credentials or customer evidence in evaluation cases or published logs.
