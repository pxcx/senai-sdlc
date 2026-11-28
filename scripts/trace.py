#!/usr/bin/env python3
"""Traceability check between docs/PRD.md and the Gherkin BDD suite.

Parses user stories ([US-XXX]) and acceptance criteria ([CA-XX]) from the PRD,
collects @US-XXX / @US-XXX.CA-XX tags from .feature files and reports gaps.

Usage:
  python3 trace.py [--root .] [--prd docs/PRD.md] [--features DIR ...] [--plan PLAN.md]

Exit code: 0 when no issues, 1 when issues were found, 2 on usage/parse errors.
Output: JSON on stdout.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

US_HEADER = re.compile(r"^#{1,6}\s*\[(US-\d{3,})\](.*)$")
CA_LINE = re.compile(r"\[(CA-\d{2,})\]")
TAG = re.compile(r"@(US-\d{3,})(?:\.(CA-\d{2,}))?(?![\w.-])")
SCENARIO_KW = re.compile(r"^\s*(Scenario Outline|Scenario Template|Scenario|Example|Feature|Rule):")
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "target", "build", "dist", ".tox"}


def is_deprecated(line: str) -> bool:
    return "deprecated" in line.lower()


def parse_prd(path: str) -> dict:
    stories: dict[str, dict] = {}
    current = None
    with open(path, encoding="utf-8") as fh:
        in_comment = False
        for raw in fh:
            line = raw.rstrip("\n")
            # ignore HTML comments (template examples)
            if "<!--" in line and "-->" not in line:
                in_comment = True
                continue
            if in_comment:
                if "-->" in line:
                    in_comment = False
                continue
            m = US_HEADER.match(line)
            if m:
                current = m.group(1)
                stories[current] = {
                    "title": m.group(2).strip(),
                    "deprecated": is_deprecated(line),
                    "inferred": "[inferida]" in line,
                    "criteria": {},
                }
                continue
            if current and line.lstrip().startswith("#"):
                # a different heading closes the current story
                current = None
                continue
            if current:
                cm = CA_LINE.search(line)
                if cm and line.lstrip().startswith(("-", "*")):
                    stories[current]["criteria"][cm.group(1)] = {
                        "deprecated": is_deprecated(line) or stories[current]["deprecated"],
                    }
    return stories


def find_features(root: str, dirs: list[str]) -> list[str]:
    bases = [os.path.join(root, d) for d in dirs] if dirs else [root]
    found = []
    for base in bases:
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for f in filenames:
                if f.endswith(".feature"):
                    found.append(os.path.join(dirpath, f))
    return sorted(set(found))


def parse_features(files: list[str], root: str) -> list[dict]:
    """Return one entry per Feature/Scenario block with the tags applied to it."""
    blocks = []
    for path in files:
        rel = os.path.relpath(path, root)
        pending: list[tuple[str, str | None]] = []
        smoke = False
        feature_tags: list[tuple[str, str | None]] = []
        with open(path, encoding="utf-8") as fh:
            for n, raw in enumerate(fh, 1):
                line = raw.strip()
                if line.startswith("@"):
                    pending.extend(TAG.findall(line))
                    smoke = smoke or "@smoke" in line.split()
                    continue
                m = SCENARIO_KW.match(raw)
                if m:
                    kw = m.group(1)
                    tags = [(u, c or None) for u, c in pending]
                    if kw == "Feature":
                        feature_tags = tags
                    elif kw != "Rule":
                        blocks.append({
                            "file": rel, "line": n, "keyword": kw,
                            "name": raw.split(":", 1)[1].strip(),
                            "tags": tags, "feature_tags": feature_tags, "smoke": smoke,
                        })
                    pending, smoke = [], False
                elif line and not line.startswith("#"):
                    pending, smoke = [], False
    return blocks


def read_plan_covers(path: str) -> list[str]:
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    fm = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not fm:
        return []
    m = re.search(r"^covers:\s*\[(.*?)\]", fm.group(1), re.M | re.S)
    if not m:
        return []
    return [x.strip().strip("'\"") for x in m.group(1).split(",") if x.strip()]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    ap.add_argument("--prd", default="docs/PRD.md")
    ap.add_argument("--features", nargs="*", default=[], help="dirs (relative to root) to scan; default: whole repo")
    ap.add_argument("--plan", help="only check the CAs listed in this plan's 'covers' frontmatter")
    args = ap.parse_args()

    root = os.path.abspath(args.root)
    prd_path = os.path.join(root, args.prd)
    if not os.path.exists(prd_path):
        print(json.dumps({"error": f"PRD not found: {args.prd}"}))
        return 2

    stories = parse_prd(prd_path)
    blocks = parse_features(find_features(root, args.features), root)

    coverage: dict[str, list[str]] = {}
    orphan_tags, deprecated_tested, untraced = [], [], []
    for b in blocks:
        loc = f"{b['file']}:{b['line']}"
        ca_tags = [(u, c) for u, c in b["tags"] if c]
        if not ca_tags and not b["smoke"]:
            untraced.append({"scenario": b["name"], "at": loc})
        for u, c in b["tags"] + b["feature_tags"]:
            ref = f"{u}.{c}" if c else u
            story = stories.get(u)
            if story is None or (c and c not in story["criteria"]):
                orphan_tags.append({"tag": "@" + ref, "at": loc})
                continue
            dep = story["criteria"][c]["deprecated"] if c else story["deprecated"]
            if dep:
                deprecated_tested.append({"tag": "@" + ref, "at": loc})
            if c and (u, c) in ca_tags:
                coverage.setdefault(ref, []).append(loc)

    active = [f"{u}.{c}" for u, s in stories.items() for c, meta in s["criteria"].items() if not meta["deprecated"]]
    scope = active
    plan_unknown = []
    if args.plan:
        covers = read_plan_covers(os.path.join(root, args.plan) if not os.path.isabs(args.plan) else args.plan)
        plan_unknown = [c for c in covers if c not in active]
        scope = [c for c in covers if c in active]

    uncovered = [c for c in scope if c not in coverage]
    result = {
        "prd": args.prd,
        "scope": "plan" if args.plan else "all",
        "stories": len(stories),
        "active_criteria": len(active),
        "checked_criteria": len(scope),
        "covered": {c: coverage[c] for c in scope if c in coverage},
        "uncovered": uncovered,
        "orphan_tags": orphan_tags,
        "deprecated_still_tested": deprecated_tested,
        "untraced_scenarios": untraced,
        "plan_covers_unknown": plan_unknown,
        "inferred_stories": [u for u, s in stories.items() if s["inferred"]],
        "stories_without_criteria": [u for u, s in stories.items() if not s["criteria"] and not s["deprecated"]],
    }
    issues = any(result[k] for k in ("uncovered", "orphan_tags", "deprecated_still_tested",
                                      "untraced_scenarios", "plan_covers_unknown", "stories_without_criteria"))
    result["ok"] = not issues
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
