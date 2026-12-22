#!/usr/bin/env python3
from __future__ import annotations

import pathlib
import sys

MODEL_INVOCABLE = (
    "architect",
    "arena",
    "benchmark-checklist",
    "blast-radius",
    "figure-it-out",
    "interrogate",
    "no-comments",
    "setup-pstack",
    "show-me-your-work",
    "statechart",
    "swarm",
    "tdd",
    "technical-writing",
    "typescript-best-practices",
    "unslop",
)

MARK = "disable-model-invocation: true"
KEY_PREFIX = "disable-model-invocation:"


def parse_frontmatter(lines: list[str]) -> tuple[int, list[tuple[int, str]]] | None:
    if not lines or lines[0].rstrip() != "---":
        return None
    matches: list[tuple[int, str]] = []
    for idx in range(1, len(lines)):
        if lines[idx].rstrip() == "---":
            return idx, matches
        if lines[idx].lstrip().startswith(KEY_PREFIX):
            matches.append((idx, lines[idx]))
    return None


def check_skills(skills_dir: pathlib.Path) -> tuple[list[str], int, int]:
    allowlist = set(MODEL_INVOCABLE)
    discovered = sorted(p.parent.name for p in skills_dir.glob("*/SKILL.md"))
    discovered_set = set(discovered)

    problems: list[str] = []
    for name in MODEL_INVOCABLE:
        if name not in discovered_set:
            problems.append(f"allowlisted skill missing on disk: skills/{name}/SKILL.md")

    for name in discovered:
        path = skills_dir / name / "SKILL.md"
        lines = path.read_text(encoding="utf-8").splitlines()
        parsed = parse_frontmatter(lines)
        if parsed is None:
            problems.append(f"{path}: missing or unterminated YAML frontmatter")
            continue
        _, matches = parsed
        if name in allowlist:
            if matches:
                problems.append(f"{path}: allowlisted skill must not set {KEY_PREFIX}")
        else:
            canonical = len(matches) == 1 and matches[0][1].rstrip() == MARK
            if not canonical:
                if not matches:
                    problems.append(f"{path}: explicit-only skill missing canonical {MARK!r}")
                else:
                    problems.append(
                        f"{path}: non-canonical {KEY_PREFIX} line(s): {[text for _, text in matches]!r}"
                    )

    explicit_count = len(discovered) - len(allowlist & discovered_set)
    return problems, len(allowlist & discovered_set), explicit_count


def apply_skills(skills_dir: pathlib.Path) -> tuple[list[str], list[str], list[str], int, int]:
    allowlist = set(MODEL_INVOCABLE)
    discovered = sorted(p.parent.name for p in skills_dir.glob("*/SKILL.md"))
    discovered_set = set(discovered)

    errors: list[str] = []
    for name in MODEL_INVOCABLE:
        if name not in discovered_set:
            errors.append(f"allowlisted skill missing on disk: skills/{name}/SKILL.md")

    planned: list[tuple[pathlib.Path, str, bool]] = []
    for name in discovered:
        path = skills_dir / name / "SKILL.md"
        with path.open("r", encoding="utf-8", newline="") as fh:
            raw = fh.read()
        newline = "\r\n" if "\r\n" in raw else "\n"
        has_trailing_nl = raw.endswith(("\n", "\r\n"))
        lines = raw.splitlines()
        parsed = parse_frontmatter(lines)
        if parsed is None:
            errors.append(f"{path}: missing or unterminated YAML frontmatter")
            continue
        end_idx, matches = parsed
        if name in allowlist:
            if matches:
                drop = {idx for idx, _ in matches}
                new_lines = [line for idx, line in enumerate(lines) if idx not in drop]
                out = newline.join(new_lines) + (newline if has_trailing_nl else "")
                planned.append((path, out, False))
        else:
            canonical = len(matches) == 1 and matches[0][1].rstrip() == MARK
            if not canonical:
                drop = {idx for idx, _ in matches}
                new_lines = [line for idx, line in enumerate(lines) if idx not in drop]
                insert_at = end_idx - len(drop)
                new_lines.insert(insert_at, MARK)
                out = newline.join(new_lines) + (newline if has_trailing_nl else "")
                planned.append((path, out, not matches))

    if errors:
        return errors, [], [], len(allowlist & discovered_set), len(discovered) - len(allowlist & discovered_set)

    changed: list[str] = []
    newly_marked: list[str] = []
    for path, out, is_new in planned:
        with path.open("w", encoding="utf-8", newline="") as fh:
            fh.write(out)
        changed.append(str(path))
        if is_new:
            newly_marked.append(path.parent.name)

    explicit_count = len(discovered) - len(allowlist)
    return [], changed, newly_marked, len(allowlist), explicit_count


def main() -> int:
    check = "--check" in sys.argv[1:]
    skills_dir = pathlib.Path("skills")
    if not skills_dir.is_dir():
        sys.exit("Run this from the repo root.")

    if check:
        problems, invocable_count, explicit_count = check_skills(skills_dir)
        for problem in problems:
            print(f"problem: {problem}")
        if problems:
            print(f"{len(problems)} disclosure check failure(s).")
            return 1
        print(f"{invocable_count} model-invocable, {explicit_count} explicit-only, 0 stale.")
        return 0

    errors, changed, newly_marked, invocable_count, explicit_count = apply_skills(skills_dir)
    if errors:
        for err in errors:
            print(f"error: {err}", file=sys.stderr)
        return 1

    for path_str in changed:
        print(f"updated: {path_str}")
    for name in newly_marked:
        print(f"new skill marked explicit-only: {name}")
    print(f"{invocable_count} model-invocable, {explicit_count} explicit-only, {len(changed)} changed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
