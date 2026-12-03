"""The repository's layout, held by tests rather than by convention.

``kairos/`` is the library and is imported; ``runners/`` is executed; nothing else ships code. The
runners were moved out of the repository root, and nothing imports most of them, so a broken import
or a stale usage line in one would go unnoticed until someone tried to reproduce a result with it.
"""

from __future__ import annotations

import ast
import contextlib
import importlib
import io
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNERS = sorted(p for p in (ROOT / "runners").glob("*.py") if p.name != "__init__.py")


class TestLayout(unittest.TestCase):

    def test_no_code_is_left_at_the_repository_root(self):
        stray = sorted(p.name for p in ROOT.glob("*.py"))
        self.assertEqual(stray, [], "runners live in runners/, library code in kairos/")

    def test_the_runner_set_is_not_empty(self):
        """Every check below iterates RUNNERS; an empty list would pass all of them."""
        self.assertGreaterEqual(len(RUNNERS), 20)

    def test_every_runner_imports_without_side_effects(self):
        """Work happens only under ``__main__``. A runner that computes or prints at import time
        cannot be imported by its siblings or checked here without running it."""
        for path in RUNNERS:
            with self.subTest(runner=path.stem):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    importlib.import_module(f"runners.{path.stem}")
                self.assertEqual(out.getvalue(), "", f"{path.name} prints at import time")

    def test_every_runner_documents_a_command_that_runs_from_here(self):
        """The usage line is the reproduction instruction. ``python gatem.py`` stopped working
        when the runners moved, so each must name the module form."""
        for path in RUNNERS:
            with self.subTest(runner=path.stem):
                doc = ast.get_docstring(ast.parse(path.read_text(encoding="utf-8"))) or ""
                self.assertIn(f"python -m runners.{path.stem}", doc)
                self.assertNotRegex(doc, r"python [a-z0-9_]+\.py",
                                    "a usage line that names the old root-level path")

    def test_runners_import_each_other_only_within_a_gate_family(self):
        """Cross-family code belongs in ``kairos``. These edges each record that one gate builds
        on another's registered rule or measured constant; a new edge should be a decision."""
        allowed = {
            ("align", "scanc"), ("recall", "scanc"),                         # Gate C3 alignment
            ("gate4", "gated"),                                              # Class C: D.0 -> 4.0
            ("replicate", "gate1"),                                          # Class A: Looks 2-3
            ("gate3", "gatem"), ("gatem2", "gatem"), ("gatem2", "gate3"),    # maker family
            ("gaten", "gatem"), ("gater", "gatem"), ("gates", "gatem"), ("scanm", "gatem"),
        }
        edges = set()
        for path in RUNNERS:
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    m = re.fullmatch(r"runners\.(\w+)", node.module)
                    if m:
                        edges.add((path.stem, m.group(1)))
        self.assertEqual(edges - allowed, set(), "a runner imports across gate families")


if __name__ == "__main__":
    unittest.main()
