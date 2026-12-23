"""Contract checks for the workflow's selected execution paths, without launching tests."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import yaml

from test_work import REPO_ROOT, work


class Routing(unittest.TestCase):
    def commands(self, branch="", requested="", draft="true", files=()):
        y = yaml.safe_load((REPO_ROOT / ".github/workflows/verify.yml").read_text())
        step = y["jobs"]["verify"]["steps"][-1]["run"]
        script = step.split("python - <<'PY'\n", 1)[1].rsplit("\nPY", 1)[0]
        calls = []

        def run(cmd, *args, **kwargs):
            calls.append((cmd, kwargs.get("shell", False)))

        def output(cmd, *args, **kwargs):
            if cmd[:2] == ["git", "diff"]:
                return "\n".join(files)
            if "--list-stories" in cmd:
                return "US-010 TF-025\nUS-011 TF-026\n"
            raise AssertionError(cmd)

        with tempfile.NamedTemporaryFile() as f, patch.dict(os.environ, {
            "HEAD_BRANCH": branch, "REQUESTED_ID": requested, "BASE_SHA": "base",
            "DRAFT": draft, "GITHUB_STEP_SUMMARY": f.name,
        }), patch.object(subprocess, "run", run), patch.object(subprocess, "check_output", output):
            # The workflow reads from its repository root as in CI.
            with patch.object(Path, "cwd", return_value=REPO_ROOT):
                exec(script, {})
        return calls

    def test_selected_levels_and_fail_closed(self):
        graph = work.load_graph(REPO_ROOT)
        for args, selected in [
            (dict(branch="task/T-004-editor"), "T-004"),
            (dict(requested="US-010"), "US-010"),
            (dict(requested="LEV-01"), "LEV-01"),
            (dict(branch="delivery/lev-01", draft="false"), "LEV-01"),
            (dict(branch="integration/lev-02-method-065", draft="false"), "LEV-02"),
        ]:
            with self.subTest(selected=selected):
                calls = self.commands(**args)
                self.assertEqual([cmd for cmd, shell in calls if shell], [graph.nodes[selected]["verify_cmd"]])
                if selected.startswith("T-"):
                    self.assertTrue(any("check-scope" in cmd for cmd, _ in calls))
        draft = self.commands(branch="delivery/lev-01", files=["matrix/config.yaml"])
        self.assertFalse(any(shell or "discover" in cmd for cmd, shell in draft))
        with self.assertRaises(SystemExit):
            self.commands(branch="fix/unknown", files=["src/app/main.js"])
        with self.assertRaises(SystemExit):
            self.commands(requested="T-004")
        method = self.commands(branch="method/change", files=[".github/workflows/verify.yml"])
        self.assertTrue(any("discover" in cmd for cmd, _ in method))
        self.assertFalse(any(shell for _, shell in method))
        method_doc = self.commands(branch="docs/method-update", files=["docs/delivery-method.md"])
        self.assertTrue(any("validate" in cmd for cmd, _ in method_doc))
        self.assertTrue(any("discover" in cmd for cmd, _ in method_doc))
        self.assertFalse(any(shell for _, shell in method_doc))
        harness = self.commands(branch="method/change", files=["tests/offline.py"])
        self.assertEqual([cmd[-1] for cmd, _ in harness if "--story" in cmd], ["US-010", "US-011"])
        self.assertFalse(any("npm test" in cmd for cmd, shell in harness if shell))
