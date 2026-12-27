"""Verify the public NFR template and the data consumed by map and metric tools.

These tests inspect the documented Markdown headings and YAML fields locally.
Integration with any downstream graph reader is a separate test.
"""

import yaml
import importlib.util
import re
import sys

import pytest

from skill_paths import skill_path

TEMPLATE = skill_path("govkit-feature-create") / "references" / "feature-template.md"
NFR_CATEGORIES = {"performance", "security", "availability", "scalability", "observability", "compliance"}
REFERENCE_KEYS = {
    "problems": "problem",
    "decisions": "decision",
    "personas": "persona",
    "evidence": "evidence",
    "findings": "finding",
}


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


repo_ingest = _load(
    "repo_ingest_for_nfrs_refs", skill_path("govkit-map-render") / "scripts" / "repo_ingest.py"
)
emit_metrics = _load(
    "emit_metrics_for_nfrs_refs", skill_path("govkit-metrics-emit") / "scripts" / "emit_metrics.py"
)


def read_references(text):
    """Extract the documented identifiers from fenced YAML in the template."""
    pairs = []
    for data in re.findall(r"^\x60{3}yaml\n(references:\n.*?)^\x60{3}$", text, re.M | re.S):
        records = yaml.safe_load(data)["references"]
        for key, kind in REFERENCE_KEYS.items():
            values = records.get(key, [])
            assert isinstance(values, list)
            pairs.extend((kind, value) for value in values)
    return pairs


def read_nfr_categories(text):
    prose = re.sub(r"^\x60{3}[^\n]*\n.*?^\x60{3}$", "", text, flags=re.M | re.S)
    names = [title.strip().casefold() for title in re.findall(r"^## (.+)$", prose, re.M)]
    selected = [tag for tag in names if tag in NFR_CATEGORIES]
    if len(selected) != len(set(selected)):
        raise ValueError("duplicate category")
    return selected


def template_nfrs():
    """The nfrs.md example: the body of the four-backtick fence under `## nfrs.md`."""
    text = TEMPLATE.read_text(encoding="utf-8")
    section = text.split("\n## nfrs.md", 1)[1]
    match = re.search(r"^````markdown\n(.*?)^````$", section, flags=re.M | re.S)
    assert match, "the nfrs.md example is not in a four-backtick markdown fence"
    return match.group(1)


def without_block(nfrs):
    return re.sub(r"\n```yaml\nreferences:.*?\n```\n", "\n", nfrs, flags=re.S)


def without_headings(nfrs):
    return re.sub(r"^## .*\n(?:(?!## |```).*\n)*", "", nfrs, flags=re.M)


def table_only(nfrs):
    return without_headings(without_block(nfrs))


def test_the_example_carries_a_references_block():
    nfrs = template_nfrs()
    assert without_block(nfrs) != nfrs


def test_template_contains_the_problem_thread_and_evidence_from_the_example():
    kinds = {kind for kind, _ in read_references(template_nfrs())}
    assert {"problem", "decision", "evidence"} <= kinds


def test_yaml_keeps_an_evidence_reference_with_colons_whole():
    refs = read_references(template_nfrs())
    evidence = [item for kind, item in refs if kind == "evidence"]
    assert evidence and all(":" in item and not item.startswith('"') for item in evidence)


def test_map_render_reads_the_same_nfr_rows_with_or_without_metadata():
    nfrs = template_nfrs()
    full = repo_ingest.parse_nfrs(nfrs)
    assert full == repo_ingest.parse_nfrs(table_only(nfrs))
    assert [row["dim"] for row in full] == ["Performance", "Security", "Compliance"]


def test_metrics_emit_counts_the_same_headings_with_and_without_the_block(tmp_path):
    nfrs = template_nfrs()
    with_block, plain = tmp_path / "with.md", tmp_path / "plain.md"
    with_block.write_text(nfrs, encoding="utf-8")
    plain.write_text(without_block(nfrs), encoding="utf-8")
    assert emit_metrics.count_nfr_headings(with_block) == emit_metrics.count_nfr_headings(plain)


def test_table_only_has_no_references():
    assert read_references(without_block(template_nfrs())) == []


@pytest.mark.parametrize(
    "block, expected",
    [
        ("references:\n  problems:\n    - p-1\n    - p-2\n", [("problem", "p-1"), ("problem", "p-2")]),
        ('references:\n  findings: ["reops:study:3#f1"]\n', [("finding", "reops:study:3#f1")]),
        ("references:\n  owners: [someone]\n", []),
    ],
    ids=["dash-items", "quoted-hash", "unknown-key-ignored"],
)
def test_reference_block_shape(block, expected):
    assert read_references(f"| a | b |\n\n```yaml\n{block}```\n") == expected


def test_a_block_that_is_not_first_line_references_is_not_read():
    assert read_references("```yaml\nproblems: [p-1]\n```\n") == []


# --- category headings -----------------------------------------------------------------------


def test_template_contains_one_category_per_constrained_dimension_in_the_example():
    nfrs = template_nfrs()
    table_dims = {row["dim"].lower() for row in repo_ingest.parse_nfrs(nfrs)}
    assert set(read_nfr_categories(nfrs)) == table_dims & NFR_CATEGORIES


def test_each_heading_lists_only_the_rows_of_its_dimension():
    nfrs = template_nfrs()
    ids_by_dim = {}
    for row in repo_ingest.parse_nfrs(nfrs):
        ids_by_dim.setdefault(row["dim"].lower(), set()).add(row["id"])
    for match in re.finditer(r"^## (.+)\n((?:(?!## |```).*\n)*)", nfrs, flags=re.M):
        listed = set(re.findall(r"\bN\d+\b", match.group(2)))
        assert listed == ids_by_dim[match.group(1).strip().lower()]


def test_category_headings_are_separate_from_table_rows():
    nfrs = template_nfrs()
    assert read_nfr_categories(table_only(nfrs)) == []
    assert read_nfr_categories(nfrs) != []


@pytest.mark.parametrize(
    "text, expected",
    [
        ("## performance\nN1\n## Security\nN2\n", ["performance", "security"]),
        ("## Privacy\nN4\n## Reliability\nN5\n", []),
        ("```\n## Security\n```\n", []),
        ("### Security\n# Security\n", []),
    ],
    ids=["case-insensitive", "other-areas-not-indexed", "inside-a-fence", "only-level-two"],
)
def test_category_heading_rules(text, expected):
    assert read_nfr_categories(text) == expected


def test_a_repeated_category_heading_fails_the_package():
    with pytest.raises(ValueError, match="duplicate category"):
        read_nfr_categories("## Security\nN1\n## Security\nN2\n")
