"""Test results and linked problems on the map: a dated snapshot of a tagged baseline.

The results file is written from the graph's answers, so it can be wrong, partial
or describe another version of the files. Nothing but a current, dated, complete
pass may look like one.
"""

import copy
import re

import pytest

READ_AT = "2026-12-30T12:00:00Z"


def strip_tags(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))


def item(identifier, status="passed"):
    return {"id": identifier, "status": status}


def feature(key="AI-7", folder="receipts", slugs=("own-export", "other-account")):
    return {
        "key": key, "title": "Receipt export", "sourcePath": f"/repo/features/{folder}",
        "ruleCount": 1, "scenarioCount": len(slugs),
        "rules": [{"rule": "Own account only", "id": "own", "scenarios": [
            {"name": f"Scenario {s}", "id": s, "idSource": "tag", "steps": [], "tags": []} for s in slugs]}],
    }


def answer(statuses=("passed", "failed"), folder="receipts", slugs=("own-export", "other-account"), **over):
    items = [item(f"{folder}#scenario:{s}", st) for s, st in zip(slugs, statuses)]
    counts = {}
    for st in statuses:
        counts[st] = counts.get(st, 0) + 1
    record = {
        "repository": "acme/billing", "baseline_tag": "baseline/7", "working_copy": "same",
        "verification": {"items": items, "counts": counts, "total": len(items)},
        "coverage": [{"scenario_id": items[0]["id"], "problems": ["prob-1"]},
                     {"scenario_id": items[1]["id"], "problems": []}] if len(items) > 1 else [],
    }
    record.update(over)
    return record


def results(record, folder="receipts", read_at=READ_AT):
    return {"read_at": read_at, "features": {folder: record}}


def page(render_map, record, feats=None, **kw):
    return render_map.render(feats or [feature()], {}, {}, {}, delivery=results(record, **kw))


def marks(html):
    """The status classes on scenarios, in order. The stylesheet names every class too."""
    return re.findall(r'<span class="res (res-[a-z]+)">', html)


def test_a_map_without_results_is_unchanged(render_map):
    out = render_map.render([feature()], {}, {}, {})
    assert 'class="dlv' not in out
    assert "Test results" not in strip_tags(out)


def test_each_scenario_shows_its_own_result_and_the_card_says_when(render_map):
    out = page(render_map, answer())
    text = strip_tags(out)
    assert marks(out) == ["res-pass", "res-fail"]
    assert "1 of 2 scenarios pass" in text
    assert "baseline/7" in text and READ_AT in text and "acme/billing" in text


def test_linked_problems_are_shown_and_an_unlinked_scenario_is_named(render_map):
    text = strip_tags(page(render_map, answer()))
    assert "prob-1" in text
    assert "1 scenario is not linked to a problem" in text


@pytest.mark.parametrize("coverage", [None, [], "x", [{"scenario_id": "receipts#scenario:own-export", "problems": ["prob-1"]}]])
def test_a_partial_list_of_linked_problems_is_not_shown_as_the_whole(render_map, coverage):
    out = page(render_map, answer(coverage=coverage))
    text = strip_tags(out)
    assert "Linked problems were not read, or the copy is incomplete" in text
    assert "prob-1" not in text and marks(out) == ["res-pass", "res-fail"]


@pytest.mark.parametrize("status, words", [
    ("unverified", "no result"), ("stale", "out of date"), ("skipped", "skipped"),
    ("error", "error"), ("something-new", "unknown"),
])
def test_nothing_but_a_pass_reads_as_a_pass(render_map, status, words):
    out = page(render_map, answer(statuses=(status, status)))
    assert "res-pass" not in marks(out)
    assert words in strip_tags(out)
    assert "0 of 2 scenarios pass" in strip_tags(out)


@pytest.mark.parametrize("working_copy", ["changed", "unknown", None, True])
def test_results_for_another_version_are_never_shown_as_this_one_passing(render_map, working_copy):
    out = page(render_map, answer(statuses=("passed", "passed"), working_copy=working_copy))
    assert marks(out) == ["res-old", "res-old"]
    text = strip_tags(out)
    assert "at baseline/7" in text
    assert "2 of 2 scenarios pass" not in text


def test_results_with_no_read_time_are_not_shown_as_current(render_map):
    for when in (None, "", "yesterday"):
        out = page(render_map, answer(statuses=("passed", "passed")), read_at=when)
        assert "res-pass" not in marks(out)
        assert "read time unknown" in strip_tags(out)


def test_a_feature_the_graph_does_not_hold_is_not_called_untested(render_map):
    text = strip_tags(page(render_map, {"error": "FEATURE_NOT_FOUND"}))
    assert "not found in the graph" in text
    assert "no result" not in text and "0 of" not in text


def test_a_failed_read_is_not_an_empty_one(render_map):
    text = strip_tags(page(render_map, {"error": "unreachable"}))
    assert "could not be read" in text and "unreachable" in text


def test_a_feature_missing_from_the_file_was_not_read(render_map):
    out = page(render_map, answer(), feats=[feature(), feature("AI-8", "refunds")])
    assert "not read" in strip_tags(out.split('id="AI-8"')[1])


def test_a_scenario_the_graph_does_not_hold_says_so(render_map):
    out = page(render_map, answer(), feats=[feature(slugs=("own-export", "other-account", "brand-new"))])
    assert marks(out) == ["res-pass", "res-fail", "res-none"]
    assert "1 of 3 scenarios pass" in strip_tags(out)


@pytest.mark.parametrize("damage", [
    lambda v: v["counts"].update(passed=5),
    lambda v: v.update(total=9),
    lambda v: v["items"].append(copy.deepcopy(v["items"][0])),
    lambda v: v.update(items="all passed"),
    lambda v: v.pop("counts"),
    lambda v: v["items"].append("passed"),
])
def test_a_copy_that_does_not_add_up_is_refused(render_map, damage):
    """The file is copied from tool answers. A missed page or a slip in the
    copying shows as totals that disagree, and a partial list must not be read
    as the whole."""
    record = answer(statuses=("passed", "passed"))
    damage(record["verification"])
    out = page(render_map, record)
    assert "res-pass" not in marks(out)
    assert "could not be read" in strip_tags(out)


def test_two_packages_with_one_folder_name_match_neither(render_map):
    out = page(render_map, answer(), feats=[feature("AI-7"), feature("AI-8")])
    assert marks(out) == []
    assert strip_tags(out).count("two packages here share this folder name") == 2


def test_results_match_the_folder_and_never_the_tracker_key(render_map):
    out = page(render_map, answer(folder="AI-7"), folder="AI-7")
    assert marks(out) == []


def test_two_scenarios_with_one_identifier_match_neither(render_map):
    out = page(render_map, answer(), feats=[feature(slugs=("own-export", "own-export"))])
    assert "res-pass" not in marks(out)


@pytest.mark.parametrize("raw", [[], "x", {"features": []}, {"features": {"receipts": "ok"}},
                                 {"features": {"receipts": {}}}, {}])
def test_a_malformed_file_never_takes_the_page_down(render_map, raw):
    out = render_map.render([feature()], {}, {}, {}, delivery=raw)
    assert "Receipt export" in out and marks(out) == []


def test_text_from_the_graph_is_escaped(render_map):
    record = answer(baseline_tag="<script>x</script>")
    assert "<script>x" not in page(render_map, record)


def test_results_do_not_change_the_readiness_badge(render_map):
    scores = {"AI-7": {"decision": "Blocked", "score": 6.0, "blockers": ["b"], "edits": [],
                       "summary": "s", "dimensions": []}}
    out = render_map.render([feature()], scores, {}, {}, delivery=results(answer(("passed", "passed"))))
    assert 'class="token tok-block"' in out and marks(out) == ["res-pass", "res-pass"]


def test_the_page_says_results_are_a_snapshot(render_map):
    text = strip_tags(page(render_map, answer())).lower()
    assert "snapshot" in text and "not an approval" in text


def test_the_command_line_takes_the_file(render_map, tmp_path, monkeypatch, capsys):
    import json
    import sys
    (tmp_path / "f.json").write_text(json.dumps([feature()]))
    (tmp_path / "r.json").write_text(json.dumps(results(answer())))
    out = tmp_path / "map.html"
    monkeypatch.setattr(sys, "argv", ["render_map.py", "-f", str(tmp_path / "f.json"),
                                      "-r", str(tmp_path / "r.json"), "-o", str(out)])
    assert not render_map.main()
    assert marks(out.read_text()) == ["res-pass", "res-fail"]
    (tmp_path / "r.json").write_text("{not json")
    assert not render_map.main()
    assert marks(out.read_text()) == []
    assert "results" in capsys.readouterr().out
