"""Join the graph's test results and linked problems to the features on the map.

The results file is a copy of what the graph's read tools answered, made by whoever
is building the map. `references/rendering.md`, "Test results", gives its shape. The
graph describes a tagged baseline, so two things decide how a result may be shown:
whether the files on this map are still that version, and when the graph was read.
Without both, a pass is shown as history and never as current.
"""

import os
import re
from collections import Counter

WORDS = {"passed": "passes", "failed": "fails", "skipped": "skipped", "error": "error",
         "unverified": "no result", "stale": "out of date"}
CLASSES = {"passed": "res-pass", "failed": "res-fail", "error": "res-fail", "stale": "res-old"}
READ_TIME = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d(\.\d+)?)?(Z|[+-]\d\d:\d\d)")


def folder_of(feature):
    path = feature.get("sourcePath")
    return os.path.basename(path.rstrip("/")) if isinstance(path, str) else ""


def _text(value):
    return value if isinstance(value, str) and value.strip() else ""


def _statuses(verification, folder):
    """{identifier: status}, or None when the copy is not a complete, consistent answer.

    A page that was missed or a slip in the copying shows as totals that disagree.
    """
    if not isinstance(verification, dict):
        return None
    items, counts = verification.get("items"), verification.get("counts")
    if not isinstance(items, list) or not isinstance(counts, dict):
        return None
    found = {}
    for entry in items:
        if not isinstance(entry, dict):
            return None
        identifier, status = _text(entry.get("id")), _text(entry.get("status"))
        if not status or not identifier.startswith(folder + "#") or identifier in found:
            return None
        found[identifier] = status
    stated = {k: v for k, v in counts.items() if v}
    if verification.get("total") != len(found) or stated != dict(Counter(found.values())):
        return None
    return found


def _problems(coverage, folder):
    """{scenario identifier: [problem, ...]}, or None when it was not read or is malformed."""
    if not isinstance(coverage, list):
        return None
    found = {}
    for entry in coverage:
        if not isinstance(entry, dict) or not isinstance(entry.get("problems"), list):
            return None
        identifier = _text(entry.get("scenario_id"))
        if not identifier:
            return None
        if identifier.startswith(folder + "#"):
            found[identifier] = [p for p in entry["problems"] if _text(p)]
    return found


def _one(feature, folder, record, read_at):
    if not isinstance(record, dict):
        return {"message": "could not be read"}
    error = _text(record.get("error"))
    if error == "FEATURE_NOT_FOUND":
        return {"message": "not found in the graph"}
    if error:
        return {"message": f"could not be read ({error})"}
    statuses = _statuses(record.get("verification"), folder)
    if statuses is None:
        return {"message": "could not be read: the copied answer is incomplete or does not add up"}

    current = record.get("working_copy") == "same" and bool(read_at)
    baseline = _text(record.get("baseline_tag")) or "an unnamed baseline"
    here = Counter(f'{folder}#scenario:{sc.get("id")}'
                   for r in feature.get("rules") or [] for sc in r.get("scenarios") or [])
    marks = {}
    for identifier, times in here.items():
        status = statuses.get(identifier) if times == 1 else None
        slug = identifier.split("#scenario:", 1)[1]
        if status is None:
            marks[slug] = ("res-none", "not found in the graph")
        elif current:
            marks[slug] = (CLASSES.get(status, "res-none"), WORDS.get(status, "unknown"))
        else:
            marks[slug] = ("res-old", f'{WORDS.get(status, "unknown")} at {baseline}')
    problems = _problems(record.get("coverage"), folder)
    scenarios = {i: s for i, s in statuses.items() if "#scenario:" in i}
    if problems is not None and set(problems) != set(scenarios):
        problems = None
    return {
        "marks": marks, "current": current, "baseline": baseline, "read_at": read_at,
        "changed": record.get("working_copy") == "changed",
        "repository": _text(record.get("repository")) or "repository not named",
        "passing": (sum(here[i] == 1 and scenarios.get(i) == "passed" for i in here) if current
                    else sum(s == "passed" for s in scenarios.values())),
        "of": sum(here.values()) if current else len(scenarios),
        "criteria": [(i.split("#", 1)[1], WORDS.get(s, "unknown"))
                     for i, s in statuses.items() if i not in scenarios],
        "elsewhere": sorted(i.split("#", 1)[1] for i in scenarios if i not in here),
        "problems": None if problems is None else sorted({p for ps in problems.values() for p in ps}),
        "unlinked": [] if problems is None else sorted(i for i, ps in problems.items() if not ps),
    }


def by_key(raw, feats):
    """{feature key: what its card shows}, for every feature on the map."""
    raw = raw if isinstance(raw, dict) else {}
    held = raw.get("features") if isinstance(raw.get("features"), dict) else {}
    read_at = _text(raw.get("read_at"))
    read_at = read_at if READ_TIME.fullmatch(read_at) else ""
    folders = Counter(folder_of(f) for f in feats)
    out = {}
    for feature in feats:
        folder = folder_of(feature)
        if not folder:
            view = {"message": "not matched: this record has no package folder"}
        elif folder not in held:
            view = {"message": "not read"}
        elif folders[folder] > 1:
            view = {"message": "not matched: two packages here share this folder name"}
        else:
            view = _one(feature, folder, held[folder], read_at)
        out[feature["key"]] = view
    return out
