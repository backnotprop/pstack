#!/usr/bin/env python3
"""Check that the mirror's packaging files agree with the root plugin.json.

Cursor owns the root plugin.json. This mirror adds a manifest for Claude, a
metadata file for Codex, and a marketplace file each for Claude, Codex, and
Grok Build. Each one repeats facts from the root manifest. MIRROR.md says how
to keep them in step, and this script checks that they are.

It also checks the mirror revision. Claude installs an update only when the
version in .claude-plugin/plugin.json changes. So when a file that an install
uses differs from origin/main, that version must differ too.

Run from the repo root: python3 mirror-assets/packaging-check.py
It changes nothing and exits 1 if a check fails.
"""

import json
import pathlib
import re
import subprocess
import sys

CLAUDE = ".claude-plugin/plugin.json"
CODEX = ".codex-plugin/plugin.json"
CODEX_MARKETPLACE = ".agents/plugins/marketplace.json"
MARKETPLACES = (".claude-plugin/marketplace.json", CODEX_MARKETPLACE, ".grok-plugin/marketplace.json")
MAINTAINER_ONLY = ("MIRROR.md", "SYNC-LOG.md", "mirror-assets/", "docs/platforms/")


def load(path: str) -> dict:
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def git(*args: str):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def unraised_revision(version: str):
    """Return a file that needs a new mirror revision, "" if none does, or None if git cannot tell."""
    base = git("merge-base", "HEAD", "origin/main")
    if base is None:
        return None
    old = git("show", f"{base.strip()}:{CLAUDE}")
    changed = git("diff", "--name-only", base.strip())
    if old is None or changed is None:
        return None
    used = [path for path in changed.splitlines() if not path.startswith(MAINTAINER_ONLY)]
    return used[0] if used and json.loads(old).get("version") == version else ""


def main() -> int:
    if not pathlib.Path("plugin.json").is_file():
        sys.exit("Run this from the repo root.")
    root, claude, codex = load("plugin.json"), load(CLAUDE), load(CODEX)
    name, description = root["name"], root["description"]
    problems = []

    def expect(ok: bool, problem: str) -> None:
        if not ok:
            problems.append(problem)

    for key, value in root.items():
        if key != "version":
            expect(claude.get(key) == value, f"{CLAUDE}: {key} differs from plugin.json")
    version = claude.get("version", "")
    expect(
        re.fullmatch(re.escape(root["version"]) + r"\+mirror\.[1-9][0-9]*", version) is not None,
        f"{CLAUDE}: version is {version!r}, expected {root['version']}+mirror.<n>",
    )

    interface = codex.get("interface", {})
    expect(codex.get("name") == name, f"{CODEX}: name differs from plugin.json")
    expect(interface.get("longDescription") == description, f"{CODEX}: longDescription differs from description in plugin.json")
    expect(interface.get("shortDescription", "\0") in description, f"{CODEX}: shortDescription is not part of description in plugin.json")
    expect(interface.get("developerName") == root["author"]["name"], f"{CODEX}: developerName differs from author.name in plugin.json")
    onboarding = codex.get("extensions", {}).get("com.openai", {}).get("onboardingSkill")
    for field, path in (("interface.logo", interface.get("logo")), ("onboardingSkill", onboarding)):
        expect(path is None or pathlib.Path(path).is_file(), f"{CODEX}: {field} names a missing file, {path}")

    markets = {path: load(path) for path in MARKETPLACES}
    expect(len({market.get("name") for market in markets.values()}) == 1, "the marketplace files disagree on the marketplace name")
    for path, market in markets.items():
        entries = market.get("plugins", [])
        expect([entry.get("name") for entry in entries] == [name], f"{path}: expected one plugin entry, named {name}")
        for entry in entries:
            expect(entry.get("description", description) == description, f"{path}: the entry's description differs from plugin.json")
    codex_entries = markets[CODEX_MARKETPLACE].get("plugins", [])
    expect(
        bool(codex_entries) and codex_entries[0].get("category") == interface.get("category"),
        f"{CODEX_MARKETPLACE} and {CODEX} disagree on the category",
    )

    unraised = unraised_revision(version)
    if unraised is None:
        print("Skipped the mirror revision check, because git found no origin/main.")
    elif unraised:
        problems.append(f"{unraised} changed since origin/main, so raise the number after +mirror. in {CLAUDE}")

    for problem in problems:
        print(problem)
    print(f"{len(problems)} problem{'s' if len(problems) > 1 else ''}." if problems else "The packaging files agree with plugin.json.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
