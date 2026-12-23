"""Command-line parsing and dispatch."""
from __future__ import annotations

from pathlib import Path
import argparse
import sys
from .context import cmd_context, cmd_contract, cmd_measure, cmd_slice
from .graph import load_graph
from .planning import cmd_next, cmd_plan
from .reporting import cmd_impact, cmd_report, cmd_status
from .scope import cmd_check_scope
from .validation import cmd_validate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="work.py",
        description="Pythonmotor för AI-driven krav- och leveransstyrning (metod v0.6.5).",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Sökväg till repo-roten (standard: föräldrakatalog till tools/).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("report", help="Generera samlad läsvy i Markdown")
    measure = sub.add_parser("measure", help="Mät faktiska kontexttokens med tiktoken")
    measure.add_argument("id")
    measure.add_argument("--encoding",default="o200k_base")
    measure.add_argument("--base",default="origin/main")
    sub.add_parser("status", help="Kompakt Markdown-översikt (~300–500 tokens).")
    sub.add_parser("contract", help="Extrahera agentkontraktet (§7) ur metodspecifikationen.")

    p_ctx = sub.add_parser("context", help="Kompakt arkitektur- och driftunderlag.")
    p_ctx.add_argument("--phase", required=True, choices=["arch"], help="Arbetsfas (arch).")
    p_ctx.add_argument("--domain", default=None, help="Filtrera på domän.")

    p_plan = sub.add_parser("plan", help="Topologisk byggordning, blockerade spår och kritisk linje.")
    p_plan.add_argument("--delivery", default=None, help="Filtrera på leveransskiva (t.ex. LEV-01).")

    sub.add_parser("next", help="Lista körbara Tasks med deterministiskt beräknad tier.")

    p_slice = sub.add_parser("slice", help="Kirurgiskt tvåblocks-kontextutsnitt för en nod eller Task-grupp.")
    p_slice.add_argument("id", help="Nod-ID (T-014, US-010) eller grupp (T-014+T-015).")
    p_slice.add_argument("--profile", required=True, choices=["lean", "deep", "review"], help="Kontextprofil.")
    p_slice.add_argument("--base", default="origin/main", help="Git-bas för fillista i --profile review.")

    p_imp = sub.add_parser("impact", help="Konsekvensanalys nedströms från angivet ID.")
    p_imp.add_argument("id", help="Startnodens ID.")

    p_scope = sub.add_parser("check-scope", help="Kontrollera git diff mot Taskens write_scope och spikes/-förbud.")
    p_scope.add_argument("task_id", nargs="+", help="Ett eller flera Task-ID i samma PR.")
    p_scope.add_argument("--base", default="origin/main", help="Git-bas för diff (standard: origin/main).")

    sub.add_parser("validate", help="Validera YAML-syntax, grafhygien, spårbarhet och budgetar.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = args.root.resolve() if args.root else Path(__file__).resolve().parents[2]
    graph = load_graph(root)

    if args.command != "validate" and graph.load_errors:
        print("FEL: Matrisen har inläsningsfel (kör 'python tools/work.py validate'):", file=sys.stderr)
        for err in graph.load_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    handlers = {
        "report": cmd_report, "measure": cmd_measure,
        "status": cmd_status,
        "contract": cmd_contract,
        "context": cmd_context,
        "plan": cmd_plan,
        "next": cmd_next,
        "slice": cmd_slice,
        "impact": cmd_impact,
        "check-scope": cmd_check_scope,
        "validate": cmd_validate,
    }
    return handlers[args.command](graph, args)
