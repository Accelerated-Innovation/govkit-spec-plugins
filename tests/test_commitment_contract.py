"""Pin the version 1 reader to the shared synthetic contract, including field order."""

from __future__ import annotations

import json
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
REFERENCE = ROOT / "plugins" / "govkit-specs" / "references" / "commitment-contract.md"
FIXTURE = pathlib.Path(__file__).resolve().parent / "fixtures" / "commitment_contract" / "contract.json"
SKILLS = ROOT / "plugins" / "govkit-specs" / "skills"

SHA_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
REF_RE = re.compile(r"^(?P<source>[a-z0-9][a-z0-9._-]*)/(?P<package>[A-Za-z0-9][A-Za-z0-9._-]*)"
                    r"#(?P<kind>rule|scenario):(?P<slug>[a-z0-9][a-z0-9-]*)$")


def _documented_fields():
    """The first column of the reference's "## Fields" table."""
    text = REFERENCE.read_text(encoding="utf-8")
    section = text.split("## Fields", 1)[1].split("\n## ", 1)[0]
    return [m.group(1) for m in re.finditer(r"^\| `([a-z_]+)` \|", section, re.M)]


@pytest.fixture(scope="module")
def contract():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_the_fixture_has_exactly_the_documented_fields(contract):
    documented = _documented_fields()
    assert documented, "the reference's Fields table lists no field"
    assert list(contract) == documented


def test_no_approval_is_written_into_the_contract(contract):
    flat = json.dumps(contract).lower()
    for word in ("commitment_id", "approved_by", "approver", "\"status\"", "decided_by"):
        assert word not in flat, f"the contract carries {word}"


def test_every_source_binds_a_full_revision(contract):
    assert contract["version"] == 1
    for source in contract["sources"]:
        assert set(source) == {"source_key", "repository", "revision", "path", "kind"}
        assert SHA_RE.match(source["revision"]), source["revision"]
        assert source["repository"].endswith("/" + source["source_key"])
        assert source["path"] == "features" and source["kind"] == "repository"


def test_selected_behavior_is_qualified_tagged_and_digested(contract):
    sources = {s["source_key"] for s in contract["sources"]}
    assert contract["selected_behavior"]
    for entry in contract["selected_behavior"]:
        match = REF_RE.match(entry["ref"])
        assert match, entry["ref"]
        assert match.group("source") in sources
        assert match.group("kind") == entry["kind"]
        assert entry["id_source"] == "tag"
        assert DIGEST_RE.match(entry["content_digest"])


def test_exclusions_carry_a_reason_and_open_questions_say_whether_they_block(contract):
    for entry in contract["exclusions"]:
        assert REF_RE.match(entry["ref"]) and entry["reason"].strip()
    for item in contract["unresolved_questions"]:
        assert isinstance(item["blocks_commitment"], bool)


def test_installed_reader_links_the_contract():
    reader = SKILLS / "govkit-feature-create" / "SKILL.md"
    assert "`../../references/commitment-contract.md`" in reader.read_text()
    assert (reader.parent / "../../references/commitment-contract.md").resolve() == REFERENCE
