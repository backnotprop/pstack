#!/usr/bin/env python3
"""Replay the three drift-check cases on throwaway copies of this repo.

  original tail   the README below `<!-- mirror:end -->` that this repo shipped before
                  the fix must fail R1 at the marker
  fixed tree      the current tree must pass every rule
  allowed diff    a file that MIRROR.md lists as changed may differ from upstream and
                  the check still passes

A fourth case proves an undeclared edit fails R2. Every case runs
`scripts/check_mirror_drift.py` on a copy of the working tree.

Run from the repo root: python3 scripts/test_mirror_drift.py
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHECKER = REPO / "scripts" / "check_mirror_drift.py"
ORIGINAL_REV = "c872a7f"  # parent of the fix; still reachable from main
ALLOWED_DIFF = "skills/setup-pstack/SKILL.md"
UNDECLARED = "docs/guide/01-setup.md"


def copy_repo(dest: Path) -> Path:
    shutil.copytree(
        REPO,
        dest,
        ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__", ".venv"),
    )
    return dest


def run_check(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(root / "scripts" / "check_mirror_drift.py"), "--root", str(root)],
        capture_output=True,
        text=True,
    )


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class DriftCheckCases(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="pstack-drift-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_original_readme_tail_fails_r1(self) -> None:
        root = copy_repo(self.tmp / "original")
        try:
            original = subprocess.run(
                ["git", "-C", str(REPO), "show", f"{ORIGINAL_REV}:README.md"],
                capture_output=True,
                check=True,
            ).stdout
        except (subprocess.CalledProcessError, FileNotFoundError) as exc:
            self.skipTest(f"cannot read {ORIGINAL_REV}:README.md from git ({exc})")
        (root / "README.md").write_bytes(original)
        result = run_check(root)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("FAIL [R1 readme] README.md:87:", result.stdout)
        self.assertIn("must match upstream README.md byte for byte", result.stdout)

    def test_fixed_tree_passes(self) -> None:
        root = copy_repo(self.tmp / "fixed")
        result = run_check(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS:", result.stdout)
        self.assertNotIn("FAIL [", result.stdout)

    def test_allowed_difference_passes(self) -> None:
        root = copy_repo(self.tmp / "allowed")
        manifest = json.loads((root / "mirror-assets" / "upstream-manifest.json").read_text(encoding="utf-8"))
        entry = manifest["files"][ALLOWED_DIFF]
        self.assertNotEqual(
            sha256((root / ALLOWED_DIFF).read_bytes()),
            entry["sha256"],
            f"{ALLOWED_DIFF} is listed as changed but matches upstream; the case would be vacuous",
        )
        self.assertTrue((root / "docs" / "harness" / "antigravity.md").is_file())
        result = run_check(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS:", result.stdout)

    def test_undeclared_edit_fails_r2(self) -> None:
        root = copy_repo(self.tmp / "undeclared")
        target = root / UNDECLARED
        target.write_bytes(target.read_bytes() + b"\n<!-- drift fixture -->\n")
        result = run_check(root)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"FAIL [R2 upstream-file] {UNDECLARED}:", result.stdout)
        self.assertIn("content differs from the pinned upstream copy", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
