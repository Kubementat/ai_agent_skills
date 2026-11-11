#!/usr/bin/env python3
"""Compact git repository overview for the /visualize skill.

Runs a handful of cheap git commands in one process and prints a single JSON
object to stdout. Designed for speed: everything finishes in well under a
second on normal repos, with hard caps on how much history is parsed.

Usage:
    python3 git_overview.py [path]   # defaults to current directory
"""

import json
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, date

MAX_LOG_COMMITS = 400      # cap for history-derived stats
GRAPH_LINES = 120          # cap for the ASCII commit graph
TOP_FILES = 10
TOP_CONTRIBUTORS = 10


def git(root: str, *args: str, timeout: int = 10) -> str:
    """Run a git command in `root`, return stdout, empty string on failure."""
    try:
        return subprocess.run(
            ["git", "-C", root, *args],
            capture_output=True, text=True, timeout=timeout,
        ).stdout
    except Exception:
        return ""


def iso_week(day: date) -> str:
    y, w, _ = day.isocalendar()
    return f"{y}-W{w:02d}"


def main() -> int:
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    if git(root, "rev-parse", "--is-inside-work-tree").strip() != "true":
        print(json.dumps({"error": f"not a git repository: {root}"}))
        return 1

    repo_name = git(root, "rev-parse", "--show-toplevel").strip().rstrip("/").split("/")[-1]
    branch = git(root, "rev-parse", "--abbrev-ref", "HEAD").strip()

    # Whole-history metadata (single format line per commit, cheap).
    dates_raw = git(root, "log", "--all", "--pretty=%ad", "--date=short").splitlines()
    num_commits = sum(1 for _ in dates_raw)
    date_range = [min(dates_raw), max(dates_raw)] if dates_raw else [None, None]

    # Weekly activity from the already-fetched dates.
    weekly: Counter = Counter()
    for d in dates_raw:
        try:
            weekly[iso_week(date.fromisoformat(d))] += 1
        except ValueError:
            pass

    # Contributors (no-merges, so merge-only noise doesn't inflate counts).
    contrib = Counter()
    for line in git(root, "shortlog", "-sn", "--no-merges", "--all").splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and parts[1].strip():
            contrib[parts[1].strip()] = int(parts[0])

    # Branches: name, last commit date + subject.
    branches = []
    fmt = "%(refname:short)|%(committerdate:short)|%(subject)"
    for line in git(root, "for-each-ref", f"--format={fmt}", "refs/heads").splitlines():
        parts = line.split("|", 2)
        if len(parts) == 3:
            branches.append({"name": parts[0], "last_date": parts[1], "last_msg": parts[2]})
    branches.sort(key=lambda b: b["last_date"], reverse=True)

    # Hot files over recent history (name-only, no diffs).
    hot: Counter = Counter()
    for line in git(root, "log", f"-{MAX_LOG_COMMITS}", "--pretty=", "--name-only").splitlines():
        line = line.strip()
        if line:
            hot[line] += 1

    # File-type distribution over tracked files.
    ext_count: Counter = Counter()
    tracked_files = []
    for f in git(root, "ls-files").splitlines():
        tracked_files.append(f)
        base = f.rsplit("/", 1)[-1]
        ext = base.rsplit(".", 1)[-1] if "." in base else ""
        ext_count[f".{ext.lower()}" if ext else "(no extension)"] += 1

    # Top-level directory map (depth 1, file counts).
    dir_map: dict = defaultdict(int)
    for f in tracked_files:
        if "/" in f:
            dir_map[f.split("/", 1)[0]] += 1
        else:
            dir_map["/"] += 1

    # Working tree state.
    status_raw = git(root, "status", "--porcelain")
    if not status_raw.strip():
        working_tree = "clean"
    else:
        st = Counter(line[:2].strip() or "mod" for line in status_raw.splitlines())
        working_tree = ", ".join(f"{v} {k}" for k, v in st.most_common())

    # Compact ASCII commit graph (all refs).
    graph = "\n".join(
        git(root, "log", "--graph", "--oneline", "--all", "-n", "40").splitlines()[:GRAPH_LINES]
    )

    tags = len([l for l in git(root, "tag").splitlines() if l.strip()])

    out = {
        "repo": repo_name,
        "current_branch": branch,
        "commit_count": num_commits,
        "date_range": {"first": date_range[0], "last": date_range[1]},
        "tags": tags,
        "working_tree": working_tree,
        "tracked_files": len(tracked_files),
        "contributors": [{"name": n, "commits": c} for n, c in contrib.most_common(TOP_CONTRIBUTORS)],
        "branches": branches,
        "activity_weekly": sorted(({"week": w, "commits": c} for w, c in weekly.items()),
                                  key=lambda x: x["week"]),
        "hot_files": [{"file": f, "commits": c} for f, c in hot.most_common(TOP_FILES)],
        "file_types": [{"ext": e, "files": n} for e, n in ext_count.most_common(12)],
        "top_level_dirs": dict(sorted(dir_map.items(), key=lambda kv: -kv[1])[:15]),
        "graph": graph,
    }
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
