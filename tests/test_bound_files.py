"""Exercise the installed reader with real, disposable Git repositories."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = Path(os.environ.get("GOVKIT_TEST_PLUGIN", ROOT / "plugins/govkit-specs"))
SCRIPT = PLUGIN / "skills/govkit-feature-create/scripts/check_bound_files.py"
SHA = "0" * 40
FILES = ("feature_source.md", "acceptance.feature", "nfrs.md", "eval_criteria.yaml")


def git(path, *args):
    return subprocess.check_output([
        "git", "-C", str(path), "-c", "user.name=test", "-c", "user.email=test@example.invalid",
        "-c", "commit.gpgSign=false", "-c", "core.hooksPath=/dev/null", *args
    ], text=True).strip()


def setup(root, key, omit=None):
    repo = root / key
    repo.mkdir()
    git(repo, "init", "-q")
    for name in ("cancel-order", "other"):
        folder = repo / "features" / name
        folder.mkdir(parents=True)
        for filename in FILES:
            if filename != omit:
                (folder / filename).write_text("@scenario:already-shipped\n" if filename.endswith("feature")
                                               else f"{key}/{name}/{filename}\nKey: EXT-24\n")
    git(repo, "add", "features")
    git(repo, "commit", "-qm", "reviewed")
    return {"source_key": key, "repository": f"example/{key}", "kind": "repository",
            "path": "features", "revision": git(repo, "rev-parse", "HEAD")}


def check(tmp_path, sources, *keys):
    file = tmp_path / "contract.json"
    file.write_text(json.dumps({"version": 1, "sources": sources, "selected_behavior": [
        {"ref": s["source_key"] + "/cancel-order#scenario:already-shipped",
         "kind": "scenario", "id_source": "tag"} for s in sources]}))
    args = [sys.executable, str(SCRIPT), str(file)]
    for k in keys:
        args.extend(["--source", f"{k}={tmp_path/k}"])
    return subprocess.run(args, capture_output=True, text=True)


def test_two_repositories_distinct_packages_and_tracker_keys(tmp_path):
    sources = [setup(tmp_path, k) for k in ("orders", "shipping")]
    (tmp_path / "orders/features/other/nfrs.md").unlink()
    result = check(tmp_path, sources, "orders", "shipping")
    assert result.returncode == 0 and "Matched 8 files" in result.stdout
    assert check(tmp_path, sources, "orders").returncode == 1
    assert check(tmp_path, sources, "orders", "orders").returncode == 1
    (tmp_path / "shipping/features/cancel-order/nfrs.md").unlink()
    assert check(tmp_path, sources, "orders", "shipping").returncode == 1


@pytest.mark.parametrize("change", [*FILES, "deleted", "untracked", "symlink", "absent", "incomplete", "flat", "second"])
def test_drift_is_blocking(tmp_path, change):
    source = setup(tmp_path, "orders", "nfrs.md" if change == "incomplete" else None)
    folder = tmp_path / "orders/features/cancel-order"
    nfr = folder / "nfrs.md"
    if change == "absent":
        source["revision"] = SHA
    elif change == "untracked":
        git(tmp_path / "orders", "rm", "--cached", "features/cancel-order/nfrs.md")
    elif change == "symlink":
        copy = tmp_path / "copy"
        nfr.rename(copy)
        nfr.symlink_to(copy)
    elif change == "flat":
        (folder.parent / "cancel-order.feature").write_text("duplicate")
    elif change == "second":
        (folder / "extra.feature").write_text("duplicate")
    elif change == "deleted":
        nfr.unlink()
    elif change in FILES:
        (folder / change).write_text("changed")
    result = check(tmp_path, [source], "orders")
    assert result.returncode == 1 and "Cannot verify" in result.stderr
