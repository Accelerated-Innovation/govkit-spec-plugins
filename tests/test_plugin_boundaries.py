"""Exercise the same ten skill packages from a checkout or a Claude Code cache."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "plugins" / "govkit-specs"
PLUGIN = Path(os.environ.get("GOVKIT_TEST_PLUGIN", SOURCE)).resolve()
SKILLS = PLUGIN / "skills"
EXPECTED = {"govkit-" + n for n in (
    "agent-contract", "epic-create", "feature-create", "feature-refine",
    "workflow-create", "feature-slice", "feature-readiness", "map-render",
    "synthetic-data", "metrics-emit",
)}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def contents(folder):
    assert not any(p.is_symlink() for p in folder.rglob("*"))
    return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts}


def test_marketplace_and_installed_files():
    market = read_json(ROOT / ".claude-plugin/marketplace.json")
    entry, = market["plugins"]
    manifest = read_json(PLUGIN / ".claude-plugin/plugin.json")
    assert entry["source"] == "./plugins/govkit-specs"
    assert market["name"] == entry["name"] == manifest["name"] == "govkit-specs"
    assert not manifest.get("dependencies") and not entry.get("dependencies")
    assert re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"])
    assert {p.parent.name for p in SKILLS.glob("*/SKILL.md")} == EXPECTED
    assert {p.name for p in SKILLS.iterdir() if p.is_dir()} == EXPECTED
    assert contents(SOURCE) == contents(PLUGIN)


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_self_contained_skill(name):
    skill = SKILLS / name
    text = (skill / "SKILL.md").read_text()
    metadata = yaml.safe_load(text.split("---", 2)[1])
    assert metadata["name"] == name and metadata["description"].strip()
    for mentioned in re.findall(r"\x60(govkit-[a-z-]+)\x60", text):
        assert mentioned in EXPECTED
    # Every literal file reference in a skill must survive independent installation.
    for relative in re.findall(
        r"\x60((?:\.\./)*(?:scripts|references)/[\w./-]+\.(?:md|txt|py|json|yaml))\x60", text
    ):
        target = (skill / relative).resolve()
        assert target.is_relative_to(PLUGIN) and target.is_file(), relative
    spec = read_json(skill / "evals/evals.json")
    assert spec["skill_name"] == name
    cases = spec["evals"]
    assert cases and len({c["id"] for c in cases}) == len(cases)
    for case in cases:
        assert case["prompt"].strip() and case["expected_output"].strip()
        for ref in case.get("files", []):
            if name == "govkit-metrics-emit" and ref == "/tmp/testrepo":
                # Synthetic runtime target created by evals/runtime_metrics.py.
                continue
            target = (skill / "evals" / ref).resolve()
            assert target.is_relative_to(skill / "evals") and target.is_file(), ref


def test_reference_links():
    for doc in PLUGIN.rglob("*.md"):
        text = doc.read_text()
        for rel in re.findall(r"\]\(([^)\s#]+)(?:#[^)]*)?\)", text):
            if rel.startswith(("https://", "http://")):
                continue
            dest = (doc.parent / rel).resolve()
            assert dest.is_relative_to(PLUGIN) and dest.exists(), (doc, rel)
        if doc.is_relative_to(SKILLS):
            for rel in re.findall(r"\x60((?:\.\./)+[\w./-]+\.(?:md|py|json|yaml))\x60", text):
                dest = (doc.parent / rel).resolve()
                assert dest.is_relative_to(PLUGIN) and dest.is_file(), (doc, rel)


def test_routing_coverage(tmp_path):
    cases = read_json(ROOT / "evals/routing/cases.json")["cases"]
    assert {r["skill"] for c in cases for r in c["allowed"] if r["action"] == "skill"} == EXPECTED
    # A Claude Code update may retain older versions beside the active install.
    # Pass only this version to the catalog scanner. Keep duplicate detection on.
    catalog = tmp_path / "plugins"
    shutil.copytree(PLUGIN, catalog / "govkit-specs")
    subprocess.run([sys.executable, str(ROOT / "evals/run_routing.py"),
                    "--split", "all", "--plugins", str(catalog)],
                   cwd=tmp_path, check=True)


def test_seeded_fixture_files_are_repeatable(tmp_path):
    script = SKILLS / "govkit-synthetic-data/scripts/generator_template.py"
    def generate(directory):
        subprocess.run([sys.executable, str(script), "--outdir", directory,
                        "--seed", "42", "--volume", "15"], cwd=tmp_path, check=True)
        return contents(tmp_path / directory)
    first = generate("first")
    assert len(first) == 6 and first == generate("again")
    assert len(first[Path("example_happy_many.jsonl")].splitlines()) == 25


def test_metrics_runtime_fixtures(tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("runtime_metrics", ROOT / "evals/runtime_metrics.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.SCRIPT = SKILLS / "govkit-metrics-emit/scripts/emit_metrics.py"
    target = tmp_path / "metrics"
    assert all(module.verify(target, module.setup(target))["checks"].values())
