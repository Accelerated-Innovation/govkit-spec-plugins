"""Readiness is a report and approval is a live read. Neither is a saved go-ahead."""

import pathlib
import re

from skill_paths import skill_path

ROOT = pathlib.Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "govkit-specs"
READINESS = skill_path("govkit-feature-readiness")
TOKEN = re.compile(
    r"development[\s-]+token|\.govkit/tokens|token\.issued|readiness[\s-]+token|execution[\s-]+token"
    r"|token[\s-]+(?:decision|record|recommendation|ready|request)"
    r"|(?:approved|blocked|existing)\*?\s+token|(?:issues?|issuing|writes?)\s+(?:a\s+)?tokens?\b",
    re.IGNORECASE,
)


def test_no_skill_issues_or_writes_a_development_token():
    """The readiness skill alone may name it, to say what replaced it."""
    named = {
        p.relative_to(PLUGIN).as_posix()
        for p in PLUGIN.rglob("*")
        if p.suffix in {".md", ".py", ".json"}
        and TOKEN.search(p.read_text(encoding="utf-8"))
    }
    assert named <= {
        "skills/govkit-feature-readiness/SKILL.md",
        "skills/govkit-feature-readiness/evals/evals.json",
    }


def test_readiness_ships_no_script_that_turns_typed_facts_into_an_approval():
    assert not list((READINESS / "scripts").glob("*.py"))


def test_the_report_keeps_readiness_and_approval_on_separate_lines():
    rubric = (READINESS / "references" / "govkit-readiness-rubric.md").read_text(encoding="utf-8")
    report = rubric.split("## Required readiness report format", 1)[1]
    assert "## Readiness\nReady | Ready after edits | Not ready" in report
    assert "## Approval" in report
    for answer in ("Approved for this exact scope", "Not approved", "Could not be checked", "None recorded"):
        assert answer in report
