#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import os
import pathlib
import re
import subprocess
import sys

ANTIGRAVITY = ".antigravity-plugin/plugin.json"
ANTIGRAVITY_SCHEMA = "https://antigravity.google/schemas/v1/plugin.json"
ANTIGRAVITY_SHARED_KEYS = ("name", "version", "description", "author", "license", "keywords")
MIRROR_REPO_URL = "https://github.com/netbrah/pstack"
CLAUDE = ".claude-plugin/plugin.json"
CLAUDE_SKIP_KEYS = {"version", "extensions", "hooks"}
CLAUDE_HOOKS = "./hooks/claude-hooks.json"
CODEX_LEGACY = ".codex-plugin/plugin.json"
CODEX_HOOKS = "./hooks/codex-hooks.json"
CODEX_MARKETPLACE = ".agents/plugins/marketplace.json"
ANTIGRAVITY_HOOKS = "hooks.json"
SESSION_SCRIPT = "scripts/session-start.mjs"
DISCLOSURE_SCRIPT = "mirror-assets/skill-disclosure.py"
AGENTS = ("agents/poteto-agent.md", "agents/comment-sicko.md")
MATCHER = "startup|clear|compact"
FORBIDDEN_PATHS = (CODEX_LEGACY, ".codex-plugin", "hooks/hooks.json", "bin", "rules")
MARKETPLACES = (".claude-plugin/marketplace.json", CODEX_MARKETPLACE, ".grok-plugin/marketplace.json")
MAINTAINER_ONLY = ("MIRROR.md", "SYNC-LOG.md", "mirror-assets/", "docs/platforms/")


def load(path: str) -> dict:
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def git(*args: str):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def check_mirror_revision(version: str) -> tuple[str, str | None]:
    base = git("merge-base", "HEAD", "origin/main")
    if base is None:
        return ("skipped", None)
    old = git("show", f"{base.strip()}:{CLAUDE}")
    changed = git("diff", "--name-only", base.strip())
    untracked = git("ls-files", "--others", "--exclude-standard")
    if old is None or changed is None or untracked is None:
        return ("skipped", None)
    files = [*changed.splitlines(), *untracked.splitlines()]
    used = [path for path in files if path and not path.startswith(MAINTAINER_ONLY)]
    if used and json.loads(old).get("version") == version:
        return ("unraised", used[0])
    return ("ok", None)


def frontmatter_field(path: str, field: str):
    lines = pathlib.Path(path).read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    prefix = f"{field}:"
    for line in lines[1:]:
        if line.strip() == "---":
            return None
        if line.startswith(prefix):
            return line[len(prefix):].strip()
    return None


def load_disclosure_module():
    prev = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("skill_disclosure", DISCLOSURE_SCRIPT)
        if spec is None or spec.loader is None:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.dont_write_bytecode = prev


def main() -> int:
    if not pathlib.Path("plugin.json").is_file():
        sys.exit("Run this from the repo root.")

    problems = []

    def expect(ok: bool, problem: str) -> None:
        if not ok:
            problems.append(problem)

    for forbidden in FORBIDDEN_PATHS:
        expect(not pathlib.Path(forbidden).exists(), f"{forbidden} must not exist")

    root = load("plugin.json")
    claude = load(CLAUDE)
    name, description = root["name"], root["description"]

    for key, value in root.items():
        if key not in CLAUDE_SKIP_KEYS:
            expect(claude.get(key) == value, f"{CLAUDE}: {key} differs from plugin.json")
    expect("extensions" not in claude, f"{CLAUDE}: must not declare extensions")
    expect(claude.get("hooks") == CLAUDE_HOOKS, f"{CLAUDE}: hooks must be {CLAUDE_HOOKS!r}")
    expect(pathlib.Path(CLAUDE_HOOKS).is_file(), f"{CLAUDE}: missing hooks file {CLAUDE_HOOKS}")
    version = claude.get("version", "")
    expect(
        re.fullmatch(re.escape(root["version"]) + r"\+mirror\.[1-9][0-9]*", version) is not None,
        f"{CLAUDE}: version is {version!r}, expected {root['version']}+mirror.<n>",
    )

    expect(pathlib.Path(ANTIGRAVITY).is_file(), f"{ANTIGRAVITY}: missing manifest")
    if pathlib.Path(ANTIGRAVITY).is_file():
        agy = load(ANTIGRAVITY)
        expect(agy.get("$schema") == ANTIGRAVITY_SCHEMA, f"{ANTIGRAVITY}: $schema must be {ANTIGRAVITY_SCHEMA!r}")
        for key in ANTIGRAVITY_SHARED_KEYS:
            expect(agy.get(key) == root.get(key), f"{ANTIGRAVITY}: {key} differs from plugin.json")
        expect(agy.get("displayName") == "pstack", f"{ANTIGRAVITY}: displayName must be 'pstack'")
        expect(agy.get("homepage") == MIRROR_REPO_URL, f"{ANTIGRAVITY}: homepage must be {MIRROR_REPO_URL!r}")
        expect(agy.get("repository") == MIRROR_REPO_URL, f"{ANTIGRAVITY}: repository must be {MIRROR_REPO_URL!r}")
        expect("suggestedPrompts" not in agy, f"{ANTIGRAVITY}: must not declare suggestedPrompts")
        agy_logo = agy.get("logo")
        expect(isinstance(agy_logo, str) and pathlib.Path(agy_logo).is_file(), f"{ANTIGRAVITY}: logo names a missing file, {agy_logo}")

    openai = root.get("extensions", {}).get("com.openai")
    expect(isinstance(openai, dict), "plugin.json: missing extensions.com.openai")
    interface = openai.get("interface", {}) if isinstance(openai, dict) else {}
    if isinstance(openai, dict):
        expect(interface.get("displayName") == "pstack", "plugin.json: extensions.com.openai.interface.displayName must be 'pstack'")
        expect(interface.get("websiteURL") == MIRROR_REPO_URL, f"plugin.json: extensions.com.openai.interface.websiteURL must be {MIRROR_REPO_URL!r}")
        expect(interface.get("longDescription") == description, "plugin.json: extensions.com.openai.interface.longDescription differs from description")
        expect(interface.get("shortDescription", "\0") in description, "plugin.json: extensions.com.openai.interface.shortDescription is not part of description")
        expect(interface.get("developerName") == root["author"]["name"], "plugin.json: extensions.com.openai.interface.developerName differs from author.name")
        expect(openai.get("hooks") == CODEX_HOOKS, f"plugin.json: extensions.com.openai.hooks must be {CODEX_HOOKS!r}")
        for field, rel in (
            ("interface.logo", interface.get("logo")),
            ("onboardingSkill", openai.get("onboardingSkill")),
            ("hooks", openai.get("hooks")),
        ):
            expect(isinstance(rel, str) and pathlib.Path(rel).is_file(), f"plugin.json: extensions.com.openai.{field} names a missing file, {rel}")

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
        f"{CODEX_MARKETPLACE} and plugin.json extensions.com.openai disagree on the category",
    )

    script_path = pathlib.Path(SESSION_SCRIPT)
    expect(script_path.is_file(), f"{SESSION_SCRIPT}: missing script")
    expect(os.access(script_path, os.X_OK), f"{SESSION_SCRIPT}: must be executable")

    if pathlib.Path(ANTIGRAVITY_HOOKS).is_file():
        agy_hooks = load(ANTIGRAVITY_HOOKS)
        entries = agy_hooks.get("poteto-mode", {}).get("SessionStart")
        expect(isinstance(entries, list) and len(entries) == 1, f"{ANTIGRAVITY_HOOKS}: expected poteto-mode.SessionStart flat array with 1 entry")
        if isinstance(entries, list) and entries:
            cmd = entries[0].get("command", "")
            expect(entries[0].get("type") == "command", f"{ANTIGRAVITY_HOOKS}: hook type must be 'command'")
            expect(isinstance(cmd, str) and SESSION_SCRIPT in cmd and "--harness antigravity" in cmd, f"{ANTIGRAVITY_HOOKS}: command must run {SESSION_SCRIPT} --harness antigravity")
            expect("${PLUGIN_ROOT}" not in cmd and "${CLAUDE_PLUGIN_ROOT}" not in cmd, f"{ANTIGRAVITY_HOOKS}: command must use a relative path without PLUGIN_ROOT vars")
    else:
        problems.append(f"{ANTIGRAVITY_HOOKS}: missing hook manifest")

    if pathlib.Path(CLAUDE_HOOKS).is_file():
        claude_hooks = load(CLAUDE_HOOKS)
        groups = claude_hooks.get("hooks", {}).get("SessionStart")
        expect(isinstance(groups, list) and len(groups) == 1, f"{CLAUDE_HOOKS}: expected wrapped hooks.SessionStart array with 1 group")
        if isinstance(groups, list) and groups:
            group = groups[0]
            expect(group.get("matcher") == MATCHER, f"{CLAUDE_HOOKS}: matcher must be {MATCHER!r}")
            inner = group.get("hooks")
            expect(isinstance(inner, list) and len(inner) == 1, f"{CLAUDE_HOOKS}: expected 1 hook handler")
            if isinstance(inner, list) and inner:
                handler = inner[0]
                args = handler.get("args")
                expect(handler.get("type") == "command" and handler.get("command") == "node", f"{CLAUDE_HOOKS}: handler must use command 'node'")
                expect(
                    isinstance(args, list)
                    and args == [f"${{CLAUDE_PLUGIN_ROOT}}/{SESSION_SCRIPT}", "--harness", "claude"],
                    f"{CLAUDE_HOOKS}: args must invoke ${{CLAUDE_PLUGIN_ROOT}}/{SESSION_SCRIPT} --harness claude",
                )

    if pathlib.Path(CODEX_HOOKS).is_file():
        codex_hooks = load(CODEX_HOOKS)
        groups = codex_hooks.get("hooks", {}).get("SessionStart")
        expect(isinstance(groups, list) and len(groups) == 1, f"{CODEX_HOOKS}: expected wrapped hooks.SessionStart array with 1 group")
        if isinstance(groups, list) and groups:
            group = groups[0]
            expect(group.get("matcher") == MATCHER, f"{CODEX_HOOKS}: matcher must be {MATCHER!r}")
            inner = group.get("hooks")
            expect(isinstance(inner, list) and len(inner) == 1, f"{CODEX_HOOKS}: expected 1 hook handler")
            if isinstance(inner, list) and inner:
                handler = inner[0]
                cmd = handler.get("command", "")
                expect(handler.get("type") == "command", f"{CODEX_HOOKS}: handler type must be 'command'")
                expect("args" not in handler, f"{CODEX_HOOKS}: handler must use string command, not args")
                expect(
                    "statusMessage" not in handler,
                    f"{CODEX_HOOKS}: omit statusMessage so opted-out sessions do not show misleading text",
                )
                expect(
                    isinstance(cmd, str)
                    and f"${{PLUGIN_ROOT}}/{SESSION_SCRIPT}" in cmd
                    and "--harness codex" in cmd,
                    f"{CODEX_HOOKS}: command must invoke ${{PLUGIN_ROOT}}/{SESSION_SCRIPT} --harness codex",
                )

    for agent_path in AGENTS:
        expect(pathlib.Path(agent_path).is_file(), f"{agent_path}: missing agent file")
        if pathlib.Path(agent_path).is_file():
            expect(
                frontmatter_field(agent_path, "model") is None,
                f"{agent_path}: must not declare a model frontmatter key",
            )

    expect(pathlib.Path(DISCLOSURE_SCRIPT).is_file(), f"{DISCLOSURE_SCRIPT}: missing disclosure policy script")
    if pathlib.Path(DISCLOSURE_SCRIPT).is_file():
        disclosure = load_disclosure_module()
        expect(disclosure is not None, f"{DISCLOSURE_SCRIPT}: failed to load module")
        if disclosure is not None:
            disclosure_problems, _, _ = disclosure.check_skills(pathlib.Path("skills"))
            problems.extend(disclosure_problems)

    rev_status, rev_file = check_mirror_revision(version)
    if rev_status == "skipped":
        print("Skipped the mirror revision check, because git found no origin/main.")
    elif rev_status == "unraised":
        problems.append(f"{rev_file} changed since origin/main, so raise the number after +mirror. in {CLAUDE}")

    for problem in problems:
        print(problem)
    print(f"{len(problems)} problem{'s' if len(problems) > 1 else ''}." if problems else "The packaging files agree with plugin.json.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
