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
    def commands(self, branch="", requested="", draft="true", files=(), graph=None):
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
            with patch.object(Path, "cwd", return_value=REPO_ROOT), patch.object(work, "load_graph", return_value=graph or work.load_graph(REPO_ROOT)):
                exec(script, {})
        return calls

    def test_triggers_and_concurrency(self):
        y = yaml.safe_load((REPO_ROOT / ".github/workflows/verify.yml").read_text())
        triggers = y.get("on", y.get(True))  # PyYAML also parses "on" as True.
        self.assertEqual(set(triggers), {"pull_request", "workflow_dispatch"})
        self.assertIn("ready_for_review", triggers["pull_request"]["types"])
        self.assertIn("draft == false", y["jobs"]["verify"]["if"])
        self.assertIn("pull_request.number || github.run_id", y["concurrency"]["group"])

    def test_selected_levels_and_fail_closed(self):
        graph = work.load_graph(REPO_ROOT)
        graph.nodes["LEV-01"]["status"] = "active"
        graph.nodes["T-004"]["status"] = "ready"
        for args, selected in [
            (dict(branch="task/T-004-editor"), "T-004"),
            (dict(requested="US-010"), "US-010"),
            (dict(requested="LEV-01"), "LEV-01"),
        ]:
            with self.subTest(selected=selected):
                calls = self.commands(**args, graph=graph)
                self.assertEqual([cmd for cmd, shell in calls if shell], [graph.nodes[selected]["verify_cmd"]])
                self.assertEqual(any("report" in cmd for cmd, _ in calls), selected.startswith("LEV-"))
                if selected.startswith("LEV-"):
                    browser = [step.strip() for step in graph.nodes[selected]["verify_cmd"].split("&&")
                               if "tests/offline.py" in step]
                    self.assertEqual(browser, ["python tests/offline.py --file"])
                if selected.startswith("T-"):
                    self.assertTrue(any("check-scope" in cmd for cmd, _ in calls))
        for files in ([], ["matrix/config.yaml"], ["docs/delivery-method.md"]):
            calls = self.commands(branch="integration/lev-02-method", draft="false", files=files)
            self.assertFalse(any(shell or "discover" in cmd or "report" in cmd for cmd, shell in calls))
        with self.assertRaises(SystemExit):
            self.commands(branch="fix/unknown", files=["src/app/main.js"])
        with self.assertRaises(SystemExit):
            self.commands(branch="delivery/lev-01", draft="false", files=["src/app/main.js"], graph=graph)
        integrated = self.commands(branch="delivery/lev-01", draft="false", files=["src/app/main.js"])
        self.assertEqual([cmd for cmd, shell in integrated if shell], [graph.nodes["LEV-01"]["verify_cmd"]])
        with self.assertRaises(SystemExit):
            self.commands(requested="T-004")
        method = self.commands(branch="method/change", files=[".github/workflows/verify.yml"])
        self.assertTrue(any("test_ci_routing" in cmd for cmd, _ in method))
        self.assertFalse(any(shell for _, shell in method))
        method_doc = self.commands(branch="docs/method-update", files=["docs/delivery-method.md"])
        self.assertTrue(any("validate" in cmd for cmd, _ in method_doc))
        self.assertTrue(any("contract" in cmd for cmd, _ in method_doc))
        self.assertFalse(any(shell for _, shell in method_doc))
        harness = self.commands(branch="method/change", files=["tests/offline.py"])
        self.assertFalse(any("--story" in cmd or "playwright" in cmd for cmd, _ in harness))
        self.assertFalse(any("measure" in cmd or "report" in cmd for cmd, _ in method_doc))
        self.assertFalse(any("npm test" in cmd for cmd, shell in harness if shell))

    def test_targeted_commands_before_browser_setup(self):
        graph = work.load_graph(REPO_ROOT)
        graph.nodes["LEV-01"]["status"] = "active"
        graph.nodes["T-004"]["status"] = "ready"
        for owner, route in [("T-004", dict(branch="task/T-004-editor")), ("US-010", dict(requested="US-010"))]:
            for command in ("npm test", "node --test", "node --test 'tests/js/*.test.js'",
                            "python tests/offline.py --file", "python -m unittest discover -s tests",
                            "npm run build && npm test", "FULL=1 npm test", graph.nodes["LEV-01"]["verify_cmd"]):
                with self.subTest(owner=owner, command=command), self.assertRaisesRegex(SystemExit, "riktat"):
                    graph.nodes[owner]["verify_cmd"] = command
                    self.commands(graph=graph, **route)
        graph.nodes["T-004"]["verify_cmd"] = "python tests/offline.py --file --story US-011"
        with self.assertRaisesRegex(SystemExit, "T-004 implementerar inte US-011"):
            self.commands(branch="task/T-004-editor", graph=graph)
        for command in ("node --test --test-name-pattern 'editor saves' tests/js/plan/editor.test.js",
                        "python -m unittest test_work.TestWorkCLI.test_multi_task_group_order_scope_and_claims",
                        "python tests/offline.py --file --story US-010",
                        "python3 -m py_compile tests/offline.py && python3 tests/offline.py --list-stories"):
            graph.nodes["T-004"]["verify_cmd"] = command
            calls = self.commands(branch="task/T-004-editor", graph=graph)
            self.assertEqual([cmd for cmd, shell in calls if shell], [command])
            self.assertEqual(any("playwright" in cmd for cmd, _ in calls), "--story" in command)

    def test_group_scope_mandate_and_dedup(self):
        graph = work.load_graph(REPO_ROOT)
        graph.nodes["LEV-01"]["status"] = "active"
        graph.nodes["T-004"]["status"] = graph.nodes["T-005"]["status"] = "ready"
        graph.nodes["T-005"]["verify_cmd"] = graph.nodes["T-004"]["verify_cmd"]
        calls = self.commands(branch="task/T-004+T-005-redigering", graph=graph)
        self.assertEqual([cmd for cmd, shell in calls if shell], [graph.nodes["T-004"]["verify_cmd"]])
        self.assertEqual([cmd[cmd.index("check-scope")+1:cmd.index("--base")] for cmd,_ in calls if "check-scope" in cmd], [("T-004","T-005")])
        graph.nodes["T-005"]["verify_cmd"] = "node --test tests/js/plan/editor.test.js && node --test tests/js/regression.test.js"
        calls = self.commands(branch="task/T-004+T-005-redigering", graph=graph)
        self.assertEqual([cmd for cmd,shell in calls if shell],
                         ["node --test tests/js/plan/editor.test.js tests/js/regression.test.js"])
        graph.nodes["T-005"]["verify_cmd"] = "grep -q test tests/js/layout.test.js && node --test tests/js/layout.test.js"
        calls = self.commands(branch="task/T-004+T-005-redigering", graph=graph)
        self.assertEqual([cmd for cmd,shell in calls if shell],
                         [graph.nodes["T-004"]["verify_cmd"],graph.nodes["T-005"]["verify_cmd"]])
        for branch in ["task/T-004+T-004-test", "task/T-004+T-999-test", "task/T-004+T-025-test", "task/T-004+fel"]:
            with self.subTest(branch=branch), self.assertRaises(SystemExit):
                self.commands(branch=branch, graph=graph)
        graph.nodes["T-005"]["status"] = "done"
        with self.assertRaises(SystemExit):
            self.commands(branch="task/T-004+T-005-test", graph=graph)
        graph.nodes["T-005"]["status"] = "ready"
        graph.nodes["LEV-01"]["status"] = "in_review"
        with self.assertRaises(SystemExit):
            self.commands(branch="task/T-004+T-005-test", graph=graph)
