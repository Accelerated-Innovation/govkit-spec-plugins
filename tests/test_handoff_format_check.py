"""The Development handoff is checked by the optional validation skill, and written without it."""
import re

from skill_paths import skill_path


def check_step():
    text = (skill_path("govkit-feature-create") / "SKILL.md").read_text(encoding="utf-8")
    step = re.search(r"^5\. \*\*Check and report\.\*\*.*?(?=\n\n)", text, re.M | re.S)
    assert step, "Step B5 has no check"
    return " ".join(step.group().split())


def test_runs_the_format_check_when_its_skill_is_installed():
    assert ("When the `aipos-rapid-validation` skill is installed, also run its format check on "
            "`validation/<opportunity>/` and report what it finds.") in check_step()


def test_still_works_without_that_skill():
    step = check_step()
    assert "Check against the template." in step
    assert "When it isn't, say that the format check was not run" in step
    assert "A format check cannot authorize work." in step
