"""Compare reviewed package files against Git. This never grants authorization."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

REQUIRED = {"feature_source.md", "acceptance.feature", "nfrs.md"}


def git(root, *args):
    return subprocess.run(
        ["git", "--no-replace-objects", "-C", str(root), *args],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    ).stdout


def check_folder(root, revision, folder):
    prefix = f"features/{folder}/"
    # GovKit can also resolve a sibling flat file or the first *.feature file.
    # Never compare bytes in one file and verify behavior against a different one.
    sibling = root / f"features/{folder}.feature"
    candidates = list((root / prefix).glob("*.feature"))
    if (sibling.exists() or sibling.is_symlink()
            or candidates != [root / prefix / "acceptance.feature"]):
        raise ValueError(f"missing or ambiguous behavior file for {prefix}")
    entries = git(root, "ls-tree", "-rz", revision, "--", prefix)
    tracked = set(git(root, "ls-files", "-z", "--", prefix).split(b"\0"))
    seen = set()
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        header, raw_path = entry.split(b"\t", 1)
        mode, kind, oid = header.split()
        name = raw_path.decode("utf-8")
        if (not name.startswith(prefix) or ".." in name.split("/")
                or mode not in (b"100644", b"100755") or kind != b"blob"):
            raise ValueError(f"unsupported entry {name!r}")
        path = root / name
        if (raw_path not in tracked or not path.is_file() or path.resolve() != path
                or path.read_bytes() != git(root, "cat-file", "blob", oid.decode("ascii"))):
            raise ValueError(f"missing, untracked, linked or changed file {name!r}")
        seen.add(name[len(prefix):])
    missing = REQUIRED - seen
    if missing:
        raise ValueError(f"incomplete package {prefix} at the bound revision: {sorted(missing)}")
    return len(seen)


def check(contract, mappings):
    if contract["version"] != 1 or not contract["selected_behavior"]:
        raise ValueError("expected a nonempty version 1 selection")
    sources = {}
    for source in contract["sources"]:
        key = source["source_key"]
        if (key in sources or source["kind"] != "repository" or source["path"] != "features"
                or not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", source["revision"])):
            raise ValueError(f"invalid or duplicate source {key!r}")
        sources[key] = source["revision"]
    roots = {}
    for mapping in mappings:
        key, sep, value = mapping.partition("=")
        if not sep or not value or key not in sources or key in roots:
            raise ValueError("supply a distinct KEY=CHECKOUT for each source")
        root = Path(value).resolve(strict=True)
        if git(root, "rev-parse", "--show-prefix").strip() or root in roots.values():
            raise ValueError("use a separate repository root per source")
        roots[key] = root
    if sources.keys() != roots.keys():
        raise ValueError("checkout mappings must match all bound sources")
    selected = set()
    for item in contract["selected_behavior"]:
        ref = item["ref"]
        match = re.fullmatch(r"([^/#]+)/([A-Za-z0-9_][A-Za-z0-9_.-]*)#(scenario|rule):([^/#\s]+)", ref)
        if (not match or match[1] not in sources or match[3] != item["kind"]
                or item["id_source"] != "tag"):
            raise ValueError(f"unresolved package reference {ref!r}")
        selected.add((match[1], match[2]))
    return sum(check_folder(roots[key], sources[key], folder)
               for key, folder in sorted(selected))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path)
    parser.add_argument("--source", action="append", required=True, metavar="KEY=CHECKOUT")
    args = parser.parse_args()
    try:
        count = check(json.loads(args.contract.read_text(encoding="utf-8")), args.source)
    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f"Cannot verify bound files: {exc}", file=sys.stderr)
        return 1
    print(f"Matched {count} files from bound packages. Check IDs, external inputs and authority separately.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
