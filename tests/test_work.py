#!/usr/bin/env python3
"""Unit tests for tools/work.py (v0.6.4 requirements & delivery engine)."""
from __future__ import annotations

import contextlib
import io
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "tools"))
import work  # noqa: E402


CONTRACT_DOC = """# Metodspecifikation v0.6.4

Inledning.

<!-- ARCH-CHECKLIST:START -->
### Obligatorisk Backend- och Driftchecklista
1. Fixture: arkitekturunderlag.
2. Integritet
3. Behörighet
4. Drift
5. Backup
6. **Legacy-migrering**
<!-- ARCH-CHECKLIST:END -->

<!-- AGENT-CONTRACT:START -->
### AGENTKONTRAKT v0.6.4
1. Läs alltid via `work.py`.
2. Håll strikt `write_scope`.
<!-- AGENT-CONTRACT:END -->

Slut.
"""


def run_cli(*args: str, root: Path) -> tuple[int, str, str]:
    stdout = io.StringIO()
    stderr = io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = work.main(["--root", str(root), *args])
    return code, stdout.getvalue(), stderr.getvalue()


def write_yaml(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )


def create_minimal_repo(tmp: Path, *, active_delivery: bool = False) -> Path:
    (tmp / "docs").mkdir(parents=True, exist_ok=True)
    (tmp / "docs/method.md").write_text(CONTRACT_DOC, encoding="utf-8")
    (tmp / "src/mod_a").mkdir(parents=True, exist_ok=True)
    (tmp / "src/mod_a/app.py").write_text("VALUE = 1\n", encoding="utf-8")

    write_yaml(
        tmp / "matrix/config.yaml",
        {
            "project_id": "TestProj",
            "baseline":"approved", "baseline_ref":"fixture",
            "project_name": "TestProj",
            "method_doc": "docs/method.md",
            "domains": ["core", "payments"],
            "max_summary_chars": 200,
            "token_budgets": {"lean_slice_max": 1200},
        },
    )
    write_yaml(
        tmp / "matrix/01-behov.yaml",
        [
            {
                "id": "BEH-001",
                "type": "BEH",
                "title": "Säker hantering",
                "summary": "Användaren ska kunna skapa och spara en post lokalt.",
                "status": "approved",
                "domain": "core",
            }
        ],
    )
    write_yaml(
        tmp / "matrix/02-krav.yaml",
        [
            {
                "id": "FK-001",
                "type": "FK",
                "title": "Skapa post",
                "summary": "Systemet ska tillåta skapande av en ny post.",
                "status": "approved",
                "domain": "core",
                "derives": ["BEH-001"],
            },
            {
                "id": "IFK-001",
                "type": "IFK",
                "title": "Offline-drift",
                "summary": "Appen ska fungera helt utan nätverksanslutning.",
                "status": "approved",
                "scope": "global",
                "domain": "core",
                "derives": ["BEH-001"],
            },
        ],
    )
    write_yaml(
        tmp / "matrix/03-arkitektur.yaml",
        [
            {
                "id": "ARK-001",
                "type": "ARK",
                "title": "Enfilsarkitektur",
                "summary": "Leverera en fristående fil utan externa beroenden.",
                "status": "approved",
                "domain": "core",
                "satisfies": [{"target": "IFK-001", "mode": "AND"}],
            },
            {
                "id": "TK-001",
                "type": "TK",
                "title": "Lokal modell",
                "summary": "Håll posterna i en enkel JSON-modell i minnet.",
                "status": "approved",
                "domain": "core",
                "satisfies": [{"target": "FK-001", "mode": "AND"}],
                "depends_on": [{"target": "ARK-001", "hardness": "hard"}],
            },
            {
                "id": "BES-001",
                "type": "BES",
                "title": "UI-design för skapandevy",
                "summary": "Ljus layout med tydlig spara-knapp.",
                "status": "approved",
                "category": "design",
                "decides": ["US-001"],
            },
            {
                "id": "DEP-001",
                "type": "DEP",
                "title": "Externt API",
                "summary": "Tredjeparts-API för export.",
                "status": "open",
                "boundary": "external",
                "hardness": "hard",
            },
            {
                "id": "RISK-001",
                "type": "RISK",
                "title": "Dataförlust",
                "summary": "Osparade ändringar kan förloras vid felaktig import.",
                "status": "open",
                "severity": "critical",
                "affects": ["FK-001", "TK-001"],
            },
        ],
    )
    write_yaml(
        tmp / "matrix/deliveries/LEV-00-bootstrap.yaml",
        [
            {
                "id": "LEV-00",
                "type": "LEV",
                "title": "Bootstrap",
                "summary": "Grundskelett och testramverk.",
                "status": "done",
                "order": 0,
            },
            {
                "id":"EV-000", "type":"EV", "summary":"Bootstrap test", "status":"verified",
                "result":"pass", "revision":"abc1234", "review_ref":"PR-1", "delivery":"LEV-00",
                "evidences":["T-000"],
            },
            {
                "id": "T-000", "kind":"scaffold",
                "type": "T",
                "title": "Sätt upp skelett",
                "summary": "Skapa grundmappar och testkörning.",
                "status": "done",
                "delivery": "LEV-00",
                "implements": ["ARK-001"],
                "write_scope": ["src/**"],
                "read_refs": ["src/mod_a/app.py"],
                "verify_cmd": "pytest",
            },
        ],
    )
    write_yaml(
        tmp / "matrix/deliveries/LEV-01-core.yaml",
        [
            {
                "id": "LEV-01",
                "type": "LEV",
                "title": "Kärnflöde",
                "summary": "Första leveransskivan.",
                "status": "active" if active_delivery else "draft",
                "order": 1,
            },
            {
                "id": "EP-001",
                "type": "EP",
                "title": "Grundhantering",
                "summary": "Skapa och visa poster.",
                "status": "draft",
            },
            {
                "id": "US-001",
                "representative_tf": "TF-001",
                "type": "US",
                "title": "Skapa en post",
                "summary": "Användaren skapar en post i formuläret.",
                "status": "draft",
                "delivery": "LEV-01",
                "ui": True,
                "belongs_to": ["EP-001"],
                "derives": ["FK-001"],
                "ac": ["AC-001: Ny post sparas med rätt titel."],
            },
            {
                "id": "TF-001",
                "type": "TF",
                "title": "Verifiera skapande",
                "summary": "Skapa post och kontrollera att den visas i listan.",
                "status": "draft",
                "delivery": "LEV-01",
                "verifies": ["FK-001", "TK-001"],
                "validates": ["BEH-001", "US-001"],
                "mitigates": ["RISK-001"],
            },
            {
                "id": "T-001", "test_refs":["TF-001"],
                "type": "T",
                "title": "Implementera postmodell",
                "summary": "Skapa enkel postmodell i mod_a.",
                "status": "ready",
                "delivery": "LEV-01",
                "implements": ["US-001", "TK-001"],
                "depends_on": [{"target": "T-000", "hardness": "hard"}],
                "write_scope": ["src/mod_a/**"],
                "read_refs": ["src/mod_a/app.py"],
                "verify_cmd": "python -m unittest",
            },
            {
                "id": "T-002", "test_refs":["TF-001"],
                "type": "T",
                "title": "Implementera betalningskoppling",
                "summary": "Hantera extern koppling med hög risk.",
                "status": "ready",
                "delivery": "LEV-01",
                "min_tier": "strong",
                "implements": ["US-001"],
                "depends_on": [{"target": "T-001", "hardness": "hard"}],
                "write_scope": ["src/payments/**"],
                "read_refs": ["src/mod_a/app.py"],
                "verify_cmd": "python -m unittest",
            },
            {
                "id": "EV-001",
                "type": "EV",
                "title": "Testutfall T-001", "delivery":"LEV-01",
                "summary": "Grönt enhetstest för T-001.",
                "status": "draft",
                "evidences": ["TF-001", "T-001"],
            },
        ],
    )
    write_yaml(tmp / "matrix/changes.yaml", [])
    return tmp


class TestWorkCLI(unittest.TestCase):
    def test_validate_happy_path_and_all_core_commands(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)

            code, out, err = run_cli("validate", root=root)
            self.assertEqual(code, 0, f"stderr={err}\nstdout={out}")
            self.assertIn("OK:", out)

            # contract
            code, out, _ = run_cli("contract", root=root)
            self.assertEqual(code, 0)
            self.assertIn("AGENTKONTRAKT v0.6.4", out)
            self.assertNotIn("Inledning.", out)

            # status
            code, out, _ = run_cli("status", root=root)
            self.assertEqual(code, 0)
            self.assertIn("TestProj", out)
            self.assertIn("LEV-01", out)
            self.assertIn("T-001", out)

            # context --phase arch
            code, out, _ = run_cli("context", "--phase", "arch", "--domain", "core", root=root)
            self.assertEqual(code, 0)
            self.assertIn("Obligatorisk Backend- och Driftchecklista", out)
            self.assertIn("6. **Legacy-migrering", out)
            self.assertIn("ARK-001", out)

            # plan
            code, out, _ = run_cli("plan", "--delivery", "LEV-01", root=root)
            self.assertEqual(code, 0)
            self.assertIn("Kritisk linje", out)
            self.assertIn("T-001 -> T-002", out)

            # next: T-001 is runnable (low), T-002 is blocked by T-001
            code, out, _ = run_cli("next", root=root)
            self.assertEqual(code, 0)
            self.assertIn("T-001", out)
            self.assertIn("`low`", out)
            self.assertNotIn("T-002", out)

            # impact
            code, out, _ = run_cli("impact", "FK-001", root=root)
            self.assertEqual(code, 0)
            self.assertIn("Bör omverifieras / omprövas (T / EV / ACC)", out)
            self.assertIn("T-001", out)
            self.assertIn("EV-001", out)

    def test_slice_deterministic_block1_and_profiles(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)

            code1, out1, _ = run_cli("slice", "T-001", "--profile", "lean", root=root)
            code2, out2, _ = run_cli("slice", "US-001", "--profile", "deep", root=root)
            code3, out3, _ = run_cli("slice", "T-001", "--profile", "review", root=root)
            self.assertEqual((code1, code2, code3), (0, 0, 0))

            b1_a = out1.split("\n\n---\n\n")[0]
            b1_b = out2.split("\n\n---\n\n")[0]
            b1_c = out3.split("\n\n---\n\n")[0]
            self.assertEqual(b1_a, b1_b)
            self.assertEqual(b1_b, b1_c)
            self.assertIn("AGENTKONTRAKT v0.6.4", b1_a)
            self.assertIn("IFK-001", b1_a)
            self.assertIn("ARK-001", b1_a)

            self.assertIn("Tokenuppskattning:", out1)
            self.assertIn("Full spårbarhetsgren uppåt", out2)
            self.assertIn("Kravunderlag för oberoende granskning", out3)
            self.assertIn("Ändrade filer", out3)

            # Lean budget warning when lean_slice_max is tiny
            cfg = yaml.safe_load((root / "matrix/config.yaml").read_text(encoding="utf-8"))
            cfg["token_budgets"]["lean_slice_max"] = 50
            cfg["token_budgets"]["review_slice_max"] = 50
            write_yaml(root / "matrix/config.yaml", cfg)
            _, out_warn, _ = run_cli("slice", "T-001", "--profile", "lean", root=root)
            self.assertIn("VARNING:", out_warn)

            _, review, _ = run_cli("slice", "T-001", "--profile", "review", root=root)
            self.assertIn("**VARNING:** `--profile review`", review)

    def test_evidence_pr_number_survives_yaml(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            path = root / "matrix/deliveries/LEV-01-core.yaml"
            rows = yaml.safe_load(path.read_text())
            ev = next(r for r in rows if r["id"] == "EV-001")
            ev.update(summary="Granskning på PR #17", review_ref="CI (PR #17)")
            write_yaml(path, rows)
            code, out, _ = run_cli("validate", root=root)
            self.assertEqual(code, 0, out)
            ev.update(summary="Granskning på PR", review_ref="CI (PR")
            write_yaml(path, rows)
            code, out, _ = run_cli("validate", root=root)
            self.assertEqual(code, 1)
            for field in ("summary", "review_ref"):
                self.assertIn("EV-001 G2: avklippt " + field, out)

    def test_baseline_and_evidence_are_not_placeholder_status(self):
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            cfg = root / "matrix/config.yaml"
            config = yaml.safe_load(cfg.read_text())
            config["baseline_ref"] = ""
            write_yaml(cfg, config)
            self.assertIn("baslinje saknar beslutsreferens", run_cli("validate",root=root)[1])
            config["baseline_ref"] = "PO fixture"
            write_yaml(cfg, config)
            f = root / "matrix/01-behov.yaml"
            rows = yaml.safe_load(f.read_text())
            rows[0]["status"] = "draft"
            write_yaml(f, rows)
            self.assertIn("kravstatus motsäger", run_cli("validate",root=root)[1])
            rows[0]["status"] = "approved"
            write_yaml(f, rows)
            f = root / "matrix/deliveries/LEV-00-bootstrap.yaml"
            rows = yaml.safe_load(f.read_text())
            ev = next(n for n in rows if n["id"]=="EV-000")
            ev.update(revision="fake-sha", review_ref="not-a-review")
            write_yaml(f, rows)
            out = run_cli("validate",root=root)[1]
            self.assertIn("ogiltig Git-revision", out)
            self.assertIn("granskningsreferens", out)

    def test_multi_task_group_order_scope_and_claims(self):
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            g = work.load_graph(root)
            self.assertEqual(work.task_group_errors(g,["T-001","T-002"]),[])
            self.assertTrue(work.task_group_errors(g,["T-002","T-001"]))
            self.assertTrue(work.task_group_errors(g,["T-002"]))
            self.assertEqual(work.task_branch_ids("origin/task/T-001+T-002-funktion"),["T-001","T-002"])
            self.assertFalse(work.task_branch_ids("task/T-001+T-001-funktion"))
            git = lambda *c: subprocess.run(["git", *c], cwd=root, check=True, capture_output=True)
            git("init", "-b", "main")
            git("config", "user.email", "test@example.com")
            git("config", "user.name", "Test")
            git("add", ".")
            git("commit", "-m", "init")
            git("checkout", "-b", "task/T-001+T-002-funktion")
            (root/"src/mod_a/app.py").write_text("VALUE = 2\n")
            (root/"src/payments").mkdir()
            (root/"src/payments/app.py").write_text("VALUE = 3\n")
            git("add", ".")
            git("commit", "-m", "both")
            self.assertEqual(work.active_task_branches(root), {"T-001","T-002"})
            self.assertEqual(run_cli("check-scope", "T-001", "T-002", "--base", "main", root=root)[0],0)
            self.assertEqual(run_cli("check-scope", "T-001", "--base", "main", root=root)[0],1)
            (root/"matrix/config.yaml").write_text((root/"matrix/config.yaml").read_text()+"\n# outside\n")
            self.assertEqual(run_cli("check-scope", "T-001", "T-002", "--base", "main", root=root)[0],1)

    def test_group_slice_deduplicates_context_and_preserves_task_scope(self):
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            for profile in ("lean","review"):
                code,out,err = run_cli("slice","T-001+T-002","--profile",profile,root=root)
                self.assertEqual(code,0,err)
                self.assertEqual(out.count("# BLOCK 1"),1)
                self.assertEqual(out.count("## Fokusnod:"),2)
                self.assertEqual(out.count("## Samlad verifiering"),1)
                self.assertEqual(out.count("AC-001"),1)
                self.assertIn("write_scope",out)
                self.assertIn("test_refs:",out)
            for group in ("T-001+US-001","T-001+T-001","T-001+T-999"):
                self.assertEqual(run_cli("slice",group,"--profile","lean",root=root)[0],1)

    def test_explicit_tf_and_binding_requirements_keep_unique_criteria(self):
        graph=work.load_graph(REPO_ROOT)
        for profile in ("lean","review"):
            for tid,tf,req in [("T-018","TF-062","FK-022"),("T-025","TF-047","IFK-005")]:
                code,out,err=run_cli("slice",tid,"--profile",profile,root=REPO_ROOT)
                self.assertEqual(code,0,err)
                self.assertIn(graph.nodes[tf]["summary"],out)
                self.assertIn(graph.nodes[req]["summary"],out)
            # TK-003 is binding, not merely an indirect neighboring title.
            out=run_cli("slice","T-018","--profile",profile,root=REPO_ROOT)[1]
            self.assertIn(graph.nodes["TK-003"]["summary"],out)
    def test_real_cross_delivery_correction_slice_and_gates(self):
        import shutil
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            shutil.copytree(REPO_ROOT/"matrix",root/"matrix")
            shutil.copytree(REPO_ROOT/"docs",root/"docs")
            lev=root/"matrix/deliveries/LEV-02-fordjupning-export.yaml"
            rows=yaml.safe_load(lev.read_text())
            for n in rows:
                if n["id"]=="LEV-02": n["status"]="active"
                if n["id"]=="US-023": n["status"]="in_progress"
            existing = work.load_graph(root).nodes
            task_id, avv_id = next(
                (f"T-{n:03d}", f"AVV-{n:03d}") for n in range(999, 0, -1)
                if f"T-{n:03d}" not in existing and f"AVV-{n:03d}" not in existing
            )
            rows.append(dict(id=task_id,type="T",title="Varning och nummer",summary="Separera markerare",
                delivery="LEV-02",status="ready",implements=["US-023"],resolves=[avv_id],
                test_refs=["TF-039"],read_refs=["docs/delivery-method.md"],write_scope=["src/vyer/wheel.js"],verify_cmd="npm run build && python tests/offline.py --file --check warning-geometry"))
            write_yaml(lev,rows)
            changes=root/"matrix/changes.yaml"
            avvs=yaml.safe_load(changes.read_text())
            avvs.append(dict(id=avv_id,type="AVV",title="Överlapp",summary="Rättningsscope i LEV-02",
                status="open",blocks=[task_id],affects=["TF-028","TF-083","TF-084","US-015"]))
            write_yaml(changes,avvs)
            graph=work.load_graph(root)
            self.assertEqual(work.task_group_errors(graph,[task_id]),[])
            for tid in work.portfolio(graph,"T","LEV-01"):
                self.assertEqual(graph.nodes[tid]["status"],"done")
                self.assertNotIn(avv_id,work.inherited_blockers(graph,tid))
            for profile in ("lean","review"):
                code,out,err=run_cli("slice",task_id,"--profile",profile,root=root)
                self.assertEqual(code,0,err)
                for ident in (avv_id,"TF-028","TF-083","TF-084","TF-039","US-015","BES-026","TK-003","RISK-004"):
                    self.assertIn(ident,out)
                self.assertIn("inte nytt Task-scope",out)
            self.assertEqual(run_cli("validate",root=root)[0],0)
            graph.nodes["LEV-01"]["status"]="awaiting_acceptance"
            self.assertTrue(any(f"G4: berörd avvikelse {avv_id}" in error for error in work.gates(graph)))
            impact=run_cli("impact",avv_id,root=root)[1]
            self.assertIn("AVV-påverkan (ej Task-scope)",impact)
            self.assertIn("TF-028",impact)
            avvs[-1]["summary"]="Reproducerat i PR"
            write_yaml(changes,avvs)
            self.assertIn(f"{avv_id}: avklippt summary",run_cli("validate",root=root)[1])
            avvs[-1]["summary"]="Reproducerat i PR #28"
            write_yaml(changes,avvs)
            self.assertEqual(run_cli("validate",root=root)[0],0)
            avvs[-1]["affects"].append("FK-001")
            write_yaml(changes,avvs)
            self.assertIn("ogiltig länkriktning",run_cli("validate",root=root)[1])

    def test_scope_rename_cannot_delete_outside_group(self):
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            git = lambda *c: subprocess.run(["git", *c], cwd=root, check=True, capture_output=True)
            git("init", "-b", "main")
            git("config", "user.email", "test@example.com")
            git("config", "user.name", "Test")
            (root/"src/other").mkdir()
            (root/"src/other/x.py").write_text("X = 1\n")
            git("add", ".")
            git("commit", "-m", "init")
            git("checkout", "-b", "task/T-001+T-002-funktion")
            git("mv", "src/other/x.py", "src/mod_a/x.py")
            code, out, _ = run_cli("check-scope", "T-001", "T-002", "--base", "main", root=root)
            self.assertEqual(code,1)
            self.assertIn("Utanför write_scope: src/other/x.py",out)

    def test_completion_hints_and_light_profile(self):
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            graph = work.load_graph(root)
            graph.config["project_profile"] = "light"
            # Light does not require unused optional node types; full does.
            for k in ["RISK-001","TK-001","ARK-001"]:
                graph.nodes.pop(k)
            self.assertFalse(any(x.startswith("saknar ") for x in work.baseline_gaps(graph)))
            path = root / "matrix/deliveries/LEV-01-core.yaml"
            rows = yaml.safe_load(path.read_text())
            for n in rows:
                if n["type"]=="T": n["status"]="done"
                if n["id"]=="LEV-01": n["status"]="in_review"
            write_yaml(path, rows)
            self.assertIn("LEV-01 G3", run_cli("next",root=root)[1])
            self.assertIn("LEV-01 G4", run_cli("status",root=root)[1])
            for n in rows:
                if n["id"]=="LEV-01": n["status"]="blocked"
                if n["id"]=="T-001": n["status"]="ready"
            write_yaml(path,rows)
            self.assertIn("återaktivering av byggmandat", run_cli("next",root=root)[1])

    def test_validate_broken_yaml(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td))
            (root / "matrix/02-krav.yaml").write_text("::: [unclosed\n", encoding="utf-8")
            code, out, _ = run_cli("validate", root=root)
            self.assertEqual(code, 1)
            self.assertIn("YAML-syntaxfel", out)

    def test_validate_broken_reference_and_invalid_direction(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td))
            # Add broken ref and invalid direction (BEH cannot have derives)
            beh = yaml.safe_load((root / "matrix/01-behov.yaml").read_text(encoding="utf-8"))
            beh[0]["derives"] = ["FK-999"]
            write_yaml(root / "matrix/01-behov.yaml", beh)

            code, out, _ = run_cli("validate", root=root)
            self.assertEqual(code, 1)
            self.assertIn("ogiltig länkriktning", out)
            self.assertIn("bruten referens", out)

    def test_validate_depends_on_cycle(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td))
            lev = yaml.safe_load((root / "matrix/deliveries/LEV-01-core.yaml").read_text(encoding="utf-8"))
            for item in lev:
                if item["id"] == "T-001":
                    item["depends_on"] = [{"target": "T-002", "hardness": "hard"}]
            write_yaml(root / "matrix/deliveries/LEV-01-core.yaml", lev)

            code, out, _ = run_cli("validate", root=root)
            self.assertEqual(code, 1)
            self.assertIn("Cykel i depends_on", out)

    def test_validate_summary_too_long_and_codeblock(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td))
            krav = yaml.safe_load((root / "matrix/02-krav.yaml").read_text(encoding="utf-8"))
            krav[0]["summary"] = "A" * 250
            krav[1]["summary"] = "Krav med ```python\nprint(1)\n``` kodblock."
            write_yaml(root / "matrix/02-krav.yaml", krav)

            code, out, _ = run_cli("validate", root=root)
            self.assertEqual(code, 1)
            self.assertIn("max 200", out)
            self.assertIn("kodblock", out)

    def test_validate_undecided_or_branch_and_missing_design_bes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            arch = yaml.safe_load((root / "matrix/03-arkitektur.yaml").read_text(encoding="utf-8"))
            # Turn TK-001 into OR branch without deciding BES, and remove design BES-001
            arch = [n for n in arch if n["id"] != "BES-001"]
            for n in arch:
                if n["id"] == "TK-001":
                    n["satisfies"] = [{"target": "FK-001", "mode": "OR"}]
            write_yaml(root / "matrix/03-arkitektur.yaml", arch)

            code, out, _ = run_cli("validate", root=root)
            self.assertEqual(code, 1)
            self.assertIn("Oavgjord OR-gren", out)
            self.assertIn("saknar kopplat godkänt design-BES", out)

    def test_validate_missing_read_ref_on_ready_task(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td))
            lev = yaml.safe_load((root / "matrix/deliveries/LEV-01-core.yaml").read_text(encoding="utf-8"))
            for item in lev:
                if item["id"] == "T-001":
                    item["read_refs"] = ["src/does_not_exist.py"]
            write_yaml(root / "matrix/deliveries/LEV-01-core.yaml", lev)

            code, out, _ = run_cli("validate", root=root)
            self.assertEqual(code, 1)
            self.assertIn("read_ref 'src/does_not_exist.py' existerar inte", out)

    def test_check_scope_and_spikes_import(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td))
            git = lambda *c: subprocess.run(["git", *c], cwd=root, check=True, capture_output=True)
            git("init", "-b", "main")
            git("config", "user.email", "test@example.com")
            git("config", "user.name", "Test")
            git("add", ".")
            git("commit", "-m", "init")
            git("checkout", "-b", "task/T-001-test")

            # 1. Valid edit inside write_scope (src/mod_a/**)
            (root / "src/mod_a/app.py").write_text("VALUE = 2\n", encoding="utf-8")
            git("add", "src/mod_a/app.py")
            git("commit", "-m", "valid edit")
            code, out, _ = run_cli("check-scope", "T-001", "--base", "main", root=root)
            self.assertEqual(code, 0, out)
            self.assertIn("OK:", out)

            code, review, _ = run_cli("slice", "T-001", "--profile", "review", "--base", "main", root=root)
            self.assertEqual(code, 0, review)
            self.assertIn("M\tsrc/mod_a/app.py", review)
            self.assertNotIn("VALUE = 2", review)
            self.assertNotIn("diff --git", review)

            # 2. Forbidden import from spikes/ in production code
            (root / "src/mod_a/app.py").write_text("from spikes.proto import x\n", encoding="utf-8")
            git("add", "src/mod_a/app.py")
            git("commit", "-m", "bad spike import")
            code, out, _ = run_cli("check-scope", "T-001", "--base", "main", root=root)
            self.assertEqual(code, 1)
            self.assertIn("Förbjuden import från spikes/", out)

            # 3. File outside write_scope
            (root / "src/mod_a/app.py").write_text("VALUE = 3\n", encoding="utf-8")
            (root / "src/other").mkdir(parents=True, exist_ok=True)
            (root / "src/other/leak.py").write_text("X = 1\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-m", "out of scope")
            code, out, _ = run_cli("check-scope", "T-001", "--base", "main", root=root)
            self.assertEqual(code, 1)
            self.assertIn("Utanför write_scope: src/other/leak.py", out)

    def test_check_scope_catches_uncommitted_and_untracked_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td))
            git = lambda *c: subprocess.run(["git", *c], cwd=root, check=True, capture_output=True)
            git("init", "-b", "main")
            git("config", "user.email", "test@example.com")
            git("config", "user.name", "Test")
            git("add", ".")
            git("commit", "-m", "init")
            git("checkout", "-b", "task/T-001-uncommitted")

            # Uncommitted edit outside write_scope + untracked file outside write_scope
            (root / "docs/method.md").write_text(CONTRACT_DOC + "\nextra\n", encoding="utf-8")
            (root / "src/other").mkdir(parents=True, exist_ok=True)
            (root / "src/other/untracked.py").write_text("X = 1\n", encoding="utf-8")

            code, out, _ = run_cli("check-scope", "T-001", "--base", "main", root=root)
            self.assertEqual(code, 1)
            self.assertIn("Utanför write_scope: docs/method.md", out)
            self.assertIn("Utanför write_scope: src/other/untracked.py", out)

    def test_validate_rejects_non_design_bes_and_missing_tf_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            # Remove category from BES-001 (generic BES must not satisfy design-BES gate)
            arch = yaml.safe_load((root / "matrix/03-arkitektur.yaml").read_text(encoding="utf-8"))
            for n in arch:
                if n["id"] == "BES-001":
                    n.pop("category", None)
            write_yaml(root / "matrix/03-arkitektur.yaml", arch)
            # Remove TF-001 (missing TF coverage for FK-001, US-001, RISK-001)
            lev = yaml.safe_load((root / "matrix/deliveries/LEV-01-core.yaml").read_text(encoding="utf-8"))
            lev = [n for n in lev if n["id"] not in {"TF-001", "EV-001"}]
            write_yaml(root / "matrix/deliveries/LEV-01-core.yaml", lev)

            code, out, _ = run_cli("validate", root=root)
            self.assertEqual(code, 1)
            self.assertIn("saknar kopplat godkänt design-BES", out)
            self.assertIn("FK-001 (FK): saknar kopplat testfall (TF)", out)
            self.assertIn("RISK-001 (RISK, critical): saknar kopplat testfall (TF)", out)

    def test_next_excludes_draft_tasks_and_malformed_relations_fail_fast(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            lev = yaml.safe_load((root / "matrix/deliveries/LEV-01-core.yaml").read_text(encoding="utf-8"))
            lev.append({
                "id": "T-003",
                "type": "T",
                "title": "Utkast-task", "test_refs":["TF-001"], "read_refs":["src/mod_a/app.py"], "verify_cmd":"pytest",
                "summary": "Inte redo ännu.",
                "status": "draft",
                "delivery": "LEV-01",
                "implements": ["US-001"],
                "write_scope": ["src/mod_a/**"],
            })
            write_yaml(root / "matrix/deliveries/LEV-01-core.yaml", lev)

            code, out, _ = run_cli("next", root=root)
            self.assertEqual(code, 0)
            self.assertIn("T-001", out)
            self.assertNotIn("T-003", out)

            # Malformed relation items must fail validate AND fail fast on status
            krav = yaml.safe_load((root / "matrix/02-krav.yaml").read_text(encoding="utf-8"))
            krav[0]["derives"] = ["BEH-001", {"wrong_key": "BEH-999"}, 12345]
            write_yaml(root / "matrix/02-krav.yaml", krav)

            code_v, out_v, _ = run_cli("validate", root=root)
            self.assertEqual(code_v, 1)
            self.assertIn("ogiltig post i relationen 'derives'", out_v)

            code_s, _, err_s = run_cli("status", root=root)
            self.assertEqual(code_s, 1)
            self.assertIn("inläsningsfel", err_s)

    def test_runnable_tasks_requires_active_delivery_and_no_inherited_blockers(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # 1. Draft delivery: ready task must NOT be runnable in next or plan
            root = create_minimal_repo(Path(td), active_delivery=False)
            code, out, _ = run_cli("next", root=root)
            self.assertEqual(code, 0)
            self.assertNotIn("T-001", out)
            _, plan_out, _ = run_cli("plan", "--delivery", "LEV-01", root=root)
            self.assertIn("inaktiv leverans (LEV-01 [draft])", plan_out)

            # 2. Active delivery + unresolved hard DEP-001 on EP-001: T-001 inherits block
            lev = yaml.safe_load((root / "matrix/deliveries/LEV-01-core.yaml").read_text(encoding="utf-8"))
            for n in lev:
                if n["id"] == "LEV-01":
                    n["status"] = "active"
                elif n["id"] == "EP-001":
                    n["depends_on"] = [{"target": "DEP-001", "hardness": "hard"}]
            write_yaml(root / "matrix/deliveries/LEV-01-core.yaml", lev)
            _, out2, _ = run_cli("next", root=root)
            self.assertNotIn("T-001", out2)
            _, plan_out2, _ = run_cli("plan", "--delivery", "LEV-01", root=root)
            self.assertIn("`T-001` väntar på: DEP-001", plan_out2)

            # 3. DEP-001 verified, but open AVV blocks US-001: T-001 still blocked
            arch = yaml.safe_load((root / "matrix/03-arkitektur.yaml").read_text(encoding="utf-8"))
            for n in arch:
                if n["id"] == "DEP-001":
                    n["status"] = "verified"
            write_yaml(root / "matrix/03-arkitektur.yaml", arch)
            write_yaml(
                root / "matrix/changes.yaml",
                [{
                    "id": "AVV-001",
                    "type": "AVV",
                    "title": "Block på US-001",
                    "summary": "Öppen avvikelse på storyn.",
                    "status": "open",
                    "blocks": ["US-001"],
                }],
            )
            _, out3, _ = run_cli("next", root=root)
            self.assertNotIn("T-001", out3)

            # 4. Close AVV-001: now T-001 becomes runnable
            write_yaml(
                root / "matrix/changes.yaml",
                [{
                    "id": "AVV-001",
                    "type": "AVV",
                    "title": "Block på US-001",
                    "summary": "Stängd avvikelse.",
                    "status": "closed",
                    "blocks": ["US-001"],
                }],
            )
            self.assertIn("saknar rättning", run_cli("validate",root=root)[1])
            path = root / "matrix/deliveries/LEV-01-core.yaml"
            rows = yaml.safe_load(path.read_text())
            for row in rows:
                if row["id"] == "T-002":
                    row["resolves"] = ["AVV-001"]
            rows.append(dict(id="EV-002", type="EV", status="verified", revision="1234567",
                             summary="Omprov", result="partial", evidences=["T-002"],
                             retests=["AVV-001"], delivery="LEV-01"))
            write_yaml(path,rows)
            _, out4, _ = run_cli("next", root=root)
            self.assertIn("T-001", out4)

    def test_slice_inherits_us_ac_ep_blockers_and_tf_linked_tks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            arch = yaml.safe_load((root / "matrix/03-arkitektur.yaml").read_text(encoding="utf-8"))
            arch.append({
                "id": "BES-002",
                "type": "BES",
                "title": "Lokal modell-beslut",
                "summary": "Godkänner TK-001.",
                "status": "approved",
                "decides": ["TK-001"],
            })
            write_yaml(root / "matrix/03-arkitektur.yaml", arch)

            lev = yaml.safe_load((root / "matrix/deliveries/LEV-01-core.yaml").read_text(encoding="utf-8"))
            for n in lev:
                if n["id"] == "EP-001":
                    n["depends_on"] = [{"target": "DEP-001", "hardness": "hard"}]
                elif n["id"] == "T-001":
                    # Only linked to US-001, NOT directly to TK-001
                    n["implements"] = ["US-001"]
            write_yaml(root / "matrix/deliveries/LEV-01-core.yaml", lev)

            # Add a LEV-02 TF verifying TK-001 to verify it does NOT leak into LEV-01 slice
            write_yaml(
                root / "matrix/deliveries/LEV-02-extra.yaml",
                [
                    {
                        "id": "LEV-02",
                        "type": "LEV",
                        "title": "Senare leverans",
                        "summary": "Leverans 2.",
                        "status": "draft",
                        "order": 2,
                    },
                    {
                        "id": "TF-099",
                        "type": "TF",
                        "title": "LEV-02-test på TK-001",
                        "summary": "Får inte läcka in i LEV-01 slice.",
                        "status": "draft",
                        "delivery": "LEV-02",
                        "verifies": ["TK-001"],
                    },
                ],
            )

            # lean profile must include AC-001, TK-001, BES-002, DEP-001, RISK-001, TF-001, and NOT TF-099
            code_l, out_l, _ = run_cli("slice", "T-001", "--profile", "lean", root=root)
            self.assertEqual(code_l, 0)
            for expected in ("AC-001", "TK-001", "BES-002", "DEP-001", "RISK-001", "TF-001"):
                self.assertIn(expected, out_l)
            self.assertNotIn("TF-099", out_l)

            # deep profile must include AC-001, TK-001, BES-002, DEP-001, RISK-001, and NOT TF-099
            code_d, out_d, _ = run_cli("slice", "T-001", "--profile", "deep", root=root)
            self.assertEqual(code_d, 0)
            for expected in ("AC-001", "TK-001", "BES-002", "DEP-001", "RISK-001"):
                self.assertIn(expected, out_d)
            self.assertNotIn("TF-099", out_d)

            # review profile must also not leak TF-099
            code_r, out_r, _ = run_cli("slice", "T-001", "--profile", "review", root=root)
            self.assertEqual(code_r, 0)
            self.assertIn("TF-001", out_r)
            self.assertNotIn("TF-099", out_r)

    def test_impact_on_tk_separates_direct_and_potential_us_without_global_ifk_explosion(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            # TK-001 satisfies FK-001 AND global IFK-001
            arch = yaml.safe_load((root / "matrix/03-arkitektur.yaml").read_text(encoding="utf-8"))
            for n in arch:
                if n["id"] == "TK-001":
                    n["satisfies"] = [
                        {"target": "FK-001", "mode": "AND"},
                        {"target": "IFK-001", "mode": "AND"},
                    ]
            write_yaml(root / "matrix/03-arkitektur.yaml", arch)

            lev = yaml.safe_load((root / "matrix/deliveries/LEV-01-core.yaml").read_text(encoding="utf-8"))
            for n in lev:
                if n["id"] == "T-001":
                    # T-001 only implements US-001 (not TK-001 directly)
                    n["implements"] = ["US-001"]
            # US-002 derives FK-001 (no TF-001 link -> potential impact)
            # US-003 derives only global IFK-001 (must NOT cause whole-project explosion)
            lev.extend([
                {
                    "id": "US-002",
                    "type": "US",
                    "title": "Sekundär story på FK-001",
                    "summary": "Härleds från FK-001 utan eget TK-001-testfall.",
                    "status": "draft",
                    "delivery": "LEV-01",
                    "belongs_to": ["EP-001"],
                    "derives": ["FK-001"],
                },
                {
                    "id": "US-003",
                    "type": "US",
                    "title": "Orelaterad story på global IFK",
                    "summary": "Härleds bara från global IFK-001.",
                    "status": "draft",
                    "delivery": "LEV-01",
                    "belongs_to": ["EP-001"],
                    "derives": ["IFK-001"],
                },
            ])
            write_yaml(root / "matrix/deliveries/LEV-01-core.yaml", lev)

            code, out, _ = run_cli("impact", "TK-001", root=root)
            self.assertEqual(code, 0)
            self.assertIn("Bör omverifieras / omprövas (T / EV / ACC)", out)
            self.assertIn("T-001", out)
            self.assertIn("EV-001", out)
            self.assertIn("`US-001`", out)
            self.assertIn("Potentiellt påverkade Stories (kräver bedömning)", out)
            self.assertIn("`US-002`", out)
            self.assertNotIn("US-003", out)

    def test_task_slice_keeps_related_story_cases_as_references_not_task_proof(self):
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            path = root / "matrix/deliveries/LEV-01-core.yaml"
            rows = yaml.safe_load(path.read_text())
            rows.append(dict(id="TF-999", type="TF", status="draft",
                             summary="Unik text för samlat leveransprov", delivery="LEV-01",
                             validates=["US-001"], verifies=["TK-001"]))
            write_yaml(path, rows)
            for profile in ("lean", "review"):
                code, out, err = run_cli("slice", "T-001", "--profile", profile, root=root)
                self.assertEqual(code, 0, err)
                self.assertIn("TF-999", out)
                self.assertNotIn("Unik text för samlat leveransprov", out)
                self.assertIn("TF-001", out)
            code, out, err = run_cli("slice", "T-001", "--profile", "deep", root=root)
            self.assertEqual(code, 0, err)
            self.assertIn("Unik text för samlat leveransprov", out)

    def test_impact_changes_only_for_linked_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            path = root / "matrix/deliveries/LEV-01-core.yaml"
            rows = yaml.safe_load(path.read_text())
            def direct():
                code, out, err = run_cli("impact", "TK-001", root=root)
                self.assertEqual(code, 0, err)
                ids = re.findall(r"`([^`]+)` \(avstånd \d+\)", out)
                self.assertEqual(len(ids), len(set(ids)))
                self.assertEqual(int(re.search(r"\*\*Direkt påverkade noder:\*\* (\d+)", out).group(1)), len(ids))
                return set(ids)

            before = direct()
            rows.append(dict(id="EV-991", type="EV", status="draft",
                             summary="Belägg för berört prov", delivery="LEV-01",
                             evidences=["TF-001"]))
            rows.append(dict(id="EV-992", type="EV", status="draft",
                             summary="Belägg för orelaterad grundplatta", delivery="LEV-00",
                             evidences=["T-000"]))
            write_yaml(path, rows)
            self.assertEqual(direct(), before | {"EV-991"})

    def test_v063_git_branch_claim_bootstrap_status_enum_or_and_graph_rules(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = create_minimal_repo(Path(td), active_delivery=True)
            git = lambda *c: subprocess.run(["git", *c], cwd=root, check=True, capture_output=True)
            git("init", "-b", "main")
            git("config", "user.email", "test@example.com")
            git("config", "user.name", "Test")
            git("add", ".")
            git("commit", "-m", "init")

            # 1. Unmerged task/<T-ID>-* git branch claims T-001 in next/plan; already-merged branch does NOT
            _, out_before, _ = run_cli("next", root=root)
            self.assertIn("T-001", out_before)
            # Stale branch pointing to main (already merged) must NOT block next
            git("branch", "task/T-001-merged-stale")
            _, out_merged, _ = run_cli("next", root=root)
            self.assertIn("T-001", out_merged)
            git("branch", "-D", "task/T-001-merged-stale")
            # Branch with an unmerged commit MUST block next and show up in plan
            git("checkout", "-b", "task/T-001-in-progress")
            (root / "src/mod_a/app.py").write_text("VALUE = 99\n", encoding="utf-8")
            git("add", "src/mod_a/app.py")
            git("commit", "-m", "wip T-001")
            git("checkout", "main")
            _, out_after, _ = run_cli("next", root=root)
            self.assertNotIn("T-001", out_after)
            _, plan_after, _ = run_cli("plan", "--delivery", "LEV-01", root=root)
            self.assertIn("pågående gren (task/T-001-*)", plan_after)
            git("branch", "-D", "task/T-001-in-progress")

            # 2. Locked status enum rejects synonym 'completed'
            lev1 = yaml.safe_load((root / "matrix/deliveries/LEV-01-core.yaml").read_text(encoding="utf-8"))
            lev1_bad = [dict(n) for n in lev1]
            for n in lev1_bad:
                if n["id"] == "T-001":
                    n["status"] = "completed"
            write_yaml(root / "matrix/deliveries/LEV-01-core.yaml", lev1_bad)
            code_st, out_st, _ = run_cli("validate", root=root)
            self.assertEqual(code_st, 1)
            self.assertIn("ogiltig status 'completed'", out_st)
            write_yaml(root / "matrix/deliveries/LEV-01-core.yaml", lev1)

            # 3. Design-BES inherited from EP (without direct US link) + OR winner/rejected + CR->BES + RISK.affects
            arch = yaml.safe_load((root / "matrix/03-arkitektur.yaml").read_text(encoding="utf-8"))
            for n in arch:
                if n["id"] == "BES-001":
                    n["decides"] = ["EP-001"]  # inherited by US-001 via belongs_to
                elif n["id"] == "TK-001":
                    n["satisfies"] = [{"target": "FK-001", "mode": "OR"}]
            arch.extend([
                {
                    "id": "TK-002",
                    "type": "TK",
                    "title": "Alternativ lösning",
                    "summary": "Förlorande OR-alternativ.",
                    "status": "draft",
                    "satisfies": [{"target": "FK-001", "mode": "OR"}],
                },
                {
                    "id": "BES-002",
                    "type": "BES",
                    "title": "Välj TK-001",
                    "summary": "Låser TK-001 som vinnande gren.",
                    "status": "approved",
                    "decides": ["TK-001"],
                },
            ])
            write_yaml(root / "matrix/03-arkitektur.yaml", arch)
            # Two active OR branches must fail validate
            code_or1, out_or1, _ = run_cli("validate", root=root)
            self.assertEqual(code_or1, 1)
            self.assertIn("Flera aktiva OR-grenar", out_or1)

            # Mark losing TK-002 as rejected -> passes validate (EP design-BES inherited!) and TK-002 excluded from slice
            for n in arch:
                if n["id"] == "TK-002":
                    n["status"] = "rejected"
            write_yaml(root / "matrix/03-arkitektur.yaml", arch)
            write_yaml(
                root / "matrix/changes.yaml",
                [{
                    "id": "CR-001",
                    "type": "CR",
                    "title": "Ändra beslut BES-001",
                    "summary": "Uppdatera designbeslutet via CR.",
                    "status": "open",
                    "amends": ["BES-001"],
                }],
            )
            code_or2, out_or2, _ = run_cli("validate", root=root)
            self.assertEqual(code_or2, 0, out_or2)
            _, slice_out, _ = run_cli("slice", "T-001", "--profile", "lean", root=root)
            self.assertIn("TK-001", slice_out)
            self.assertNotIn("TK-002", slice_out)

            # 4. ACC flagged in impact alongside T and EV
            lev1_acc = yaml.safe_load((root / "matrix/deliveries/LEV-01-core.yaml").read_text(encoding="utf-8"))
            lev1_acc.append({
                "id": "ACC-001",
                "type": "ACC",
                "title": "Acceptans US-001",
                "summary": "Godkänd story.",
                "status": "approved",
                "accepts": ["US-001"],
            })
            write_yaml(root / "matrix/deliveries/LEV-01-core.yaml", lev1_acc)
            _, imp_out, _ = run_cli("impact", "TK-001", root=root)
            self.assertIn("Bör omverifieras / omprövas (T / EV / ACC)", imp_out)
            self.assertIn("ACC-001", imp_out)

            # 5. LEV-00 bootstrap active does NOT fail on future business RISK without TF
            lev0 = yaml.safe_load((root / "matrix/deliveries/LEV-00-bootstrap.yaml").read_text(encoding="utf-8"))
            lev0[0]["status"] = "active"
            lev0[0]["bootstrap"] = True
            write_yaml(root / "matrix/deliveries/LEV-00-bootstrap.yaml", lev0)
            for n in lev1_acc:
                if n["id"] == "LEV-01":
                    n["status"] = "draft"
            lev1_no_tf = [n for n in lev1_acc if n["id"] not in {"TF-001", "EV-001"}]
            for n in lev1_no_tf:
                n.pop("test_refs", None)
            config = yaml.safe_load((root / "matrix/config.yaml").read_text())
            config["baseline"] = "pending"
            write_yaml(root / "matrix/config.yaml", config)
            write_yaml(root / "matrix/deliveries/LEV-01-core.yaml", lev1_no_tf)
            code_b, out_b, _ = run_cli("validate", root=root)
            self.assertEqual(code_b, 0, out_b)

    def test_repo_migrated_matrix_validates_and_impact_tk008(self) -> None:
        code, out, err = run_cli("validate", root=REPO_ROOT)
        self.assertEqual(code, 0, f"stderr={err}\nstdout={out}")
        self.assertIn("OK:", out)

        # M1: US-014 (LEV-01) lean slice must NOT leak LEV-02 TK-005 or trigger Block 2 budget warning
        code_s, out_s, _ = run_cli("slice", "US-014", "--profile", "lean", root=REPO_ROOT)
        self.assertEqual(code_s, 0)
        self.assertIn("TK-004", out_s)
        self.assertNotIn("TK-005", out_s)
        self.assertNotIn("VARNING:", out_s)

        # M2: TK-007 (SVG, LEV-01) must NOT depend on DEP-005 (PowerPoint); TK-009 owns DEP-005
        g = work.load_graph(REPO_ROOT)
        tk7_deps = {e.target for e in g.out_edges["TK-007"] if e.relation == "depends_on"}
        tk9_deps = {e.target for e in g.out_edges["TK-009"] if e.relation == "depends_on"}
        self.assertNotIn("DEP-005", tk7_deps)
        self.assertIn("DEP-005", tk9_deps)

        code_i, out_i, _ = run_cli("impact", "TK-008", root=REPO_ROOT)
        self.assertEqual(code_i, 0)
        tasks = [f"T-{n:03}" for n in [4,5,6,7,9,10,11,12,13,14,21,22,23,24,25]]
        if "T-015" in g.nodes:
            tasks.append("T-015")
            self.assertIn("`EV-015`", out_i)
        # The report may grow with legitimate evidence and future work.
        # Assert semantic membership and consistency of the displayed count,
        # not a fixed total tied to a particular revision of the matrix.
        direct_ids = re.findall(r"`([^`]+)` \(avstånd \d+\)", out_i)
        self.assertEqual(len(direct_ids), len(set(direct_ids)))
        self.assertEqual(int(re.search(r"\*\*Direkt påverkade noder:\*\* (\d+)", out_i).group(1)), len(direct_ids))
        related_evidence = {e.source for nid in direct_ids for e in g.in_edges.get(nid, [])
                            if e.relation == "evidences" and g.nodes[e.source]["type"] == "EV"
                            and g.nodes[e.source]["status"] != "rejected"}
        self.assertTrue(related_evidence <= set(direct_ids), related_evidence - set(direct_ids))
        for node in tasks + [f"TF-{n:03}" for n in range(54, 62)]:
            self.assertIn(f"`{node}` (avstånd", out_i)
        self.assertNotIn("`T-008`", out_i)
        potential_text = out_i.split("## Potentiellt påverkade Stories (kräver bedömning)", 1)[1]
        potential_ids = re.findall(r"`(US-[^`]+)`", potential_text)
        self.assertEqual(len(potential_ids), len(set(potential_ids)))
        self.assertEqual(int(re.search(r"\*\*Potentiellt påverkade US:\*\* (\d+)", out_i).group(1)), len(potential_ids))
        self.assertTrue({"US-013", "US-017"} <= set(potential_ids))
        self.assertFalse(set(potential_ids) & set(direct_ids))
        self.assertIn("`RISK-006`", out_i)
        for uid in ("US-010", "US-014", "US-015", "US-019", "US-020", "US-021", "US-024", "US-025"):
            self.assertIn(uid, out_i)



if __name__ == "__main__":
    unittest.main()
