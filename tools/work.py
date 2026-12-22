#!/usr/bin/env python3
"""HyperActivityDisc — Python engine for AI-driven requirements & delivery (v0.6.4).

Supports the core commands defined in docs/AI-driven_krav-_och_leveransstyrning_v0.6.4.md §4:
  status, contract, context, plan, next, slice, impact, check-scope, validate, report, measure
"""
from __future__ import annotations

import argparse
from collections import defaultdict, deque
from dataclasses import dataclass, field
import fnmatch
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from typing import Any

import yaml

# ---------------------------------------------------------------------------
# Normative relation schema & status state machine (v0.6.4 §3.3, §3.4, §3.5)
# ---------------------------------------------------------------------------

VALID_NODE_TYPES = {
    "BEH", "FK", "IFK", "US", "EP", "TK", "ARK", "DEP", "RISK",
    "TF", "T", "EV", "ACC", "LEV", "BES", "CR", "AVV",
}

# relation_field -> (allowed_source_types, allowed_target_types)
RELATION_SCHEMA: dict[str, tuple[set[str], set[str]]] = {
    "derives": ({"FK", "IFK", "US"}, {"BEH", "FK", "IFK"}),
    "belongs_to": ({"US"}, {"EP"}),
    "satisfies": ({"TK", "ARK"}, {"FK", "IFK", "US"}),
    "decides": ({"BES"}, {"ARK", "TK", "EP", "US", "FK"}),
    "depends_on": ({"EP", "US", "TK", "T"}, {"EP", "US", "TK", "T", "DEP", "ARK"}),
    "affects": ({"RISK"}, {"BEH", "FK", "IFK", "US", "TK", "ARK", "DEP"}),
    "mitigates": ({"TK", "ARK", "TF"}, {"RISK"}),
    "verifies": ({"TF"}, {"FK", "IFK", "TK", "RISK"}),
    "validates": ({"TF"}, {"BEH", "US"}),
    "implements": ({"T"}, {"US", "TK", "FK", "IFK", "ARK"}),
    "evidences": ({"EV"}, {"TF", "T"}),
    "accepts": ({"ACC"}, {"LEV", "EP", "US"}),
    "amends": ({"CR"}, {"BEH", "FK", "IFK", "US", "TK", "ARK", "BES", "TF"}),
    "resolves": ({"T"}, {"AVV"}),
    "retests": ({"EV"}, {"AVV"}),
    "test_refs": ({"T"}, {"TF"}),
    "blocks": ({"AVV"}, {"T", "TF", "US", "EP"}),
}

ALLOWED_STATUSES: dict[str, set[str]] = {
    "LEV": {"draft", "ready", "active", "in_review", "awaiting_acceptance", "accepted", "blocked", "done"},
    "BEH": {"draft", "approved", "rejected"},
    "FK": {"draft", "approved", "rejected"},
    "IFK": {"draft", "approved", "rejected"},
    "ARK": {"draft", "approved", "rejected"},
    "TK": {"draft", "approved", "rejected"},
    "BES": {"draft", "approved", "rejected"},
    "EP": {"draft", "ready", "in_progress", "done", "rejected"},
    "US": {"draft", "ready", "in_progress", "done", "rejected"},
    "TF": {"draft", "ready", "in_progress", "done", "rejected"},
    "T": {"draft", "ready", "implemented", "in_review", "in_progress", "done", "blocked", "rejected"},
    "DEP": {"open", "verified", "rejected"},
    "RISK": {"open", "mitigated", "accepted", "closed"},
    "AVV": {"open", "closed"},
    "CR": {"open", "closed"},
    "EV": {"draft", "verified", "rejected"},
    "ACC": {"draft", "approved", "rejected"},
}

DONE_STATUSES = {"done", "approved", "verified", "mitigated", "accepted", "closed"}
ACTIVE_DELIVERY_STATUSES = {"active"}
READY_TASK_STATUSES = {"ready"}
OPEN_AVV_STATUSES = {"open"}

CONTRACT_START = "<!-- AGENT-CONTRACT:START -->"
CONTRACT_END = "<!-- AGENT-CONTRACT:END -->"

BACKEND_OPS_CHECKLIST = """## Obligatorisk Backend- och Driftchecklista (v0.6.4 §2.1)

Varje arkitekturförslag (`ARK`, `TK`, `RISK`, `BES`) måste uttryckligen besvara dessa 6 punkter (och ge 2–3 alternativ i klartext för väsentliga vägval):

1. **Datamodell & sanning:** Vilka entiteter är beständiga snapshots (t.ex. lagda ordrar/kvitton) och vilka är föränderlig masterdata (t.ex. produktkatalog)? Hur hanteras databasmigreringar över tid?
2. **Integritet & felhantering:** Hur skyddas kritiska flöden mot dubbelklick, nätverksavbrott, samtidiga köp och dubbla webhooks (transaktioner, låsning, idempotens)?
3. **Säkerhet & behörighet:** Hur separeras publik kund, administratör och bakgrundsjobb/webhooks? Hur hanteras hemligheter och API-nycklar?
4. **Drift, miljöer & observerbarhet:** Hur ser lokal utvecklingsmiljö, test/staging och produktion ut? Hur driftsätts koden och var syns fel och loggar när något går sönder?
5. **Backup & återställning:** Hur säkerhetskopieras databas och uppladdad media, och hur verifieras att återställning faktiskt fungerar?
6. **Legacy-migrering (vid ombyggnad):** Vilken data och vilka URL:er/integrationer måste migreras från det gamla systemet, och vad slängs enligt `BEH`-triagen?
"""

SENSITIVE_SCOPE_KEYWORDS = ("auth", "payment", "pay", "db", "schema", "migration", "contract", "security", "crypto")
SPIKE_IMPORT_PATTERNS = [
    re.compile(r"^\s*(?:from|import)\s+spikes(?:\.|\b)", re.MULTILINE),
    re.compile(r"""(?:from|import|require\s*\()\s*['"](?:\.\.?/)*spikes/""", re.MULTILINE),
    re.compile(r"""import\s*\(\s*['"](?:\.\.?/)*spikes/""", re.MULTILINE),
]


# ---------------------------------------------------------------------------
# Graph representation
# ---------------------------------------------------------------------------

@dataclass
class Edge:
    source: str
    relation: str
    target: str
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class MatrixGraph:
    root: Path
    config: dict[str, Any]
    nodes: dict[str, dict[str, Any]] = field(default_factory=dict)
    node_files: dict[str, Path] = field(default_factory=dict)
    out_edges: dict[str, list[Edge]] = field(default_factory=lambda: defaultdict(list))
    in_edges: dict[str, list[Edge]] = field(default_factory=lambda: defaultdict(list))
    load_errors: list[str] = field(default_factory=list)

    @property
    def matrix_dir(self) -> Path:
        return self.root / "matrix"

    @property
    def max_summary_chars(self) -> int:
        return int(self.config.get("max_summary_chars", 400))

    @property
    def token_budgets(self) -> dict[str, int]:
        return dict(self.config.get("token_budgets", {}))

    def method_doc_path(self) -> Path:
        rel = self.config.get("method_doc", "docs/AI-driven_krav-_och_leveransstyrning_v0.6.4.md")
        return self.root / rel


def _parse_relation_items(raw: Any, *, nid: str = "", rel_name: str = "") -> tuple[list[tuple[str, dict[str, Any]]], list[str]]:
    """Normalize a relation field value into ([(target_id, meta_dict), ...], errors)."""
    if raw is None:
        return [], []
    items = raw if isinstance(raw, list) else [raw]
    result: list[tuple[str, dict[str, Any]]] = []
    errors: list[str] = []
    for item in items:
        if isinstance(item, str) and item.strip():
            result.append((item.strip(), {}))
        elif isinstance(item, dict) and isinstance(item.get("target"), str) and item["target"].strip():
            meta = {k: v for k, v in item.items() if k != "target"}
            result.append((item["target"].strip(), meta))
        else:
            errors.append(
                f"{nid}: ogiltig post i relationen '{rel_name}': {item!r} (måste vara ID-sträng eller mappning med 'target')."
            )
    return result, errors


def load_graph(root: Path) -> MatrixGraph:
    matrix_dir = root / "matrix"
    config_path = matrix_dir / "config.yaml"
    load_errors: list[str] = []
    config: dict[str, Any] = {}

    if not config_path.exists():
        load_errors.append(f"Saknar konfigurationsfil: {config_path.relative_to(root)}")
    else:
        try:
            loaded = yaml.safe_load(config_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                config = loaded
            else:
                load_errors.append(f"Ogiltigt format i {config_path.relative_to(root)}: förväntade YAML-mappning.")
        except yaml.YAMLError as exc:
            load_errors.append(f"YAML-syntaxfel i {config_path.relative_to(root)}: {exc}")

    graph = MatrixGraph(root=root, config=config, load_errors=load_errors)

    if not matrix_dir.exists():
        graph.load_errors.append("Saknar katalog: matrix/")
        return graph

    yaml_files = sorted(
        p for p in matrix_dir.rglob("*.yaml")
        if p.name != "config.yaml"
    )
    for path in yaml_files:
        rel = path.relative_to(root)
        try:
            content = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            graph.load_errors.append(f"YAML-syntaxfel i {rel}: {exc}")
            continue
        if content is None:
            continue
        if not isinstance(content, list):
            graph.load_errors.append(f"Ogiltig struktur i {rel}: toppnivån måste vara en YAML-lista av noder.")
            continue
        for idx, item in enumerate(content):
            if not isinstance(item, dict):
                graph.load_errors.append(f"Ogiltig nod #{idx + 1} i {rel}: måste vara en mappning.")
                continue
            nid = item.get("id")
            ntype = item.get("type")
            if not nid or not isinstance(nid, str):
                graph.load_errors.append(f"Nod #{idx + 1} i {rel} saknar giltigt sträng-id.")
                continue
            if nid in graph.nodes:
                prev = graph.node_files[nid].relative_to(root)
                graph.load_errors.append(f"Dubblett-ID '{nid}' i {rel} (redan definierat i {prev}).")
                continue
            if not ntype or ntype not in VALID_NODE_TYPES:
                graph.load_errors.append(f"Nod '{nid}' i {rel} har ogiltig typ '{ntype}'.")
            graph.nodes[nid] = item
            graph.node_files[nid] = path

    # Build edges
    for nid, node in graph.nodes.items():
        for rel_name in RELATION_SCHEMA:
            if rel_name not in node:
                continue
            parsed, parse_errs = _parse_relation_items(node[rel_name], nid=nid, rel_name=rel_name)
            graph.load_errors.extend(parse_errs)
            for target_id, meta in parsed:
                edge = Edge(source=nid, relation=rel_name, target=target_id, meta=meta)
                graph.out_edges[nid].append(edge)
                graph.in_edges[target_id].append(edge)

    return graph


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def extract_contract(graph: MatrixGraph) -> str:
    doc_path = graph.method_doc_path()
    if not doc_path.exists():
        raise FileNotFoundError(f"Metodspecifikation saknas: {doc_path}")
    text = doc_path.read_text(encoding="utf-8")
    start_idx = text.find(CONTRACT_START)
    end_idx = text.find(CONTRACT_END)
    if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
        raise ValueError(
            f"Kunde inte hitta giltiga {CONTRACT_START} / {CONTRACT_END}-markörer i {doc_path}"
        )
    return text[start_idx + len(CONTRACT_START):end_idx].strip()


def estimate_tokens(text: str) -> int:
    # Deterministic, model-neutral approximation (~4 chars per token)
    return max(1, (len(text) + 3) // 4)


def is_done(node: dict[str, Any]) -> bool:
    return str(node.get("status", "")).lower() in DONE_STATUSES


def is_rejected(node: dict[str, Any] | None) -> bool:
    return bool(node) and str(node.get("status", "")).lower() == "rejected"


def is_bootstrap_delivery(node: dict[str, Any] | None) -> bool:
    return bool(node) and (bool(node.get("bootstrap")) or node.get("id") == "LEV-00")


def active_task_branches(root: Path) -> set[str]:
    """Return Task IDs (e.g. 'T-014') with unmerged local or origin task/<T-ID>-* branches."""
    def _ref_exists(ref: str) -> bool:
        try:
            res = subprocess.run(
                ["git", "rev-parse", "--verify", "--quiet", ref],
                cwd=root,
                capture_output=True,
                check=False,
            )
            return res.returncode == 0
        except OSError:
            return False

    base_ref = "origin/main" if _ref_exists("origin/main") else ("main" if _ref_exists("main") else "HEAD")
    cmds = [
        ["git", "branch", "--no-merged", base_ref, "--format=%(refname:short)", "--list", "task/*"],
        ["git", "branch", "-r", "--no-merged", base_ref, "--format=%(refname:short)", "--list", "origin/task/*"],
    ]
    claimed: set[str] = set()
    for cmd in cmds:
        try:
            proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True, check=False)
        except OSError:
            return set()
        if proc.returncode != 0:
            continue
        for line in proc.stdout.splitlines():
            ref = line.strip()
            m = re.search(r"(?:^|/)task/(T-[A-Za-z0-9]+)(?:-|$)", ref)
            if m:
                claimed.add(m.group(1))
    return claimed


def active_blockers(graph: MatrixGraph, nid: str) -> list[str]:
    blockers = []
    for edge in graph.in_edges.get(nid, []):
        if edge.relation == "blocks":
            avv = graph.nodes.get(edge.source)
            if avv and str(avv.get("status", "open")).lower() in OPEN_AVV_STATUSES:
                blockers.append(edge.source)
    return sorted(blockers)


def active_deliveries(graph: MatrixGraph) -> set[str]:
    return {
        nid for nid, node in graph.nodes.items()
        if node.get("type") == "LEV" and str(node.get("status", "")).lower() in ACTIVE_DELIVERY_STATUSES
    }


def inherited_blockers(graph: MatrixGraph, nid: str) -> list[str]:
    """Return sorted unresolved hard blockers (EP/US/TK/T/DEP/ARK/BES/AVV) directly or inherited by nid."""
    node = graph.nodes.get(nid)
    if not node or is_rejected(node):
        return []

    blockers: set[str] = set(active_blockers(graph, nid))
    ntype = node.get("type")

    def _collect_node_hard_deps_and_avv(target_id: str) -> None:
        tnode = graph.nodes.get(target_id)
        if is_rejected(tnode):
            return
        blockers.update(active_blockers(graph, target_id))
        for e in graph.out_edges.get(target_id, []):
            if e.relation == "depends_on" and str(e.meta.get("hardness", "hard")).lower() == "hard":
                dep_node = graph.nodes.get(e.target)
                if not dep_node or (not is_done(dep_node) and not is_rejected(dep_node)):
                    blockers.add(e.target)
        # Open (draft) BES directly deciding target_id blocks execution
        for e in graph.in_edges.get(target_id, []):
            if e.relation == "decides":
                bes = graph.nodes.get(e.source)
                if bes and bes.get("type") == "BES" and not is_done(bes) and not is_rejected(bes):
                    blockers.add(e.source)

    if ntype == "US":
        for be in graph.out_edges.get(nid, []):
            if be.relation == "belongs_to" and be.target in graph.nodes:
                _collect_node_hard_deps_and_avv(be.target)
    elif ntype == "T":
        for ie in graph.out_edges.get(nid, []):
            if ie.relation != "implements" or ie.target not in graph.nodes:
                continue
            tgt_id = ie.target
            tgt_node = graph.nodes[tgt_id]
            if is_rejected(tgt_node):
                continue
            _collect_node_hard_deps_and_avv(tgt_id)
            if tgt_node.get("type") == "ARK" and not is_done(tgt_node):
                blockers.add(tgt_id)
            if tgt_node.get("type") == "US":
                for be in graph.out_edges.get(tgt_id, []):
                    if be.relation == "belongs_to" and be.target in graph.nodes:
                        _collect_node_hard_deps_and_avv(be.target)
                    elif be.relation == "derives" and graph.nodes.get(be.target, {}).get("type") == "FK":
                        # Open BES on a derived FK blocks implementing tasks
                        for fk_bes in graph.in_edges.get(be.target, []):
                            if fk_bes.relation == "decides":
                                bnode = graph.nodes.get(fk_bes.source)
                                if bnode and bnode.get("type") == "BES" and not is_done(bnode) and not is_rejected(bnode):
                                    blockers.add(fk_bes.source)

    _collect_node_hard_deps_and_avv(nid)
    if ntype == "T":
        for fid in linked(graph,nid,'test_refs'):
            blockers.update(active_blockers(graph,fid))
        if node['status'] != 'done':
            blockers.difference_update(linked(graph,nid,'resolves'))
    blockers.discard(nid)
    return sorted(blockers)


def compute_task_tier(graph: MatrixGraph, tid: str) -> tuple[str, list[str]]:
    """Deterministically compute tier ('low' | 'strong') and reasons per v0.6.4 §4.3."""
    node = graph.nodes[tid]
    reasons: list[str] = []

    min_tier = str(node.get("min_tier", "")).lower()
    if min_tier == "strong":
        reasons.append("min_tier=strong")

    # Retry escalation
    if int(node.get("retry_count", 0) or 0) >= 2:
        reasons.append("eskalerad (retry_count>=2)")

    # Write scope breadth and sensitive areas
    write_scope = node.get("write_scope") or []
    top_modules: set[str] = set()
    for pat in write_scope:
        p = str(pat).strip("/")
        parts = [seg for seg in p.split("/") if seg and not seg.startswith("*")]
        if parts:
            # Treat src/<module> as module key, ignore tests/
            if parts[0] != "tests":
                mod = "/".join(parts[:2]) if parts[0] in {"src", "app", "lib"} and len(parts) > 1 else parts[0]
                top_modules.add(mod)
        low_p = p.lower()
        for kw in SENSITIVE_SCOPE_KEYWORDS:
            if kw in low_p:
                reasons.append(f"känslig scope ({kw})")
                break
    if len(top_modules) > 1:
        reasons.append(f"flera moduler ({len(top_modules)})")

    # Inspect directly implemented targets + 1 hop dependencies
    related_ids = {tid}
    for e in graph.out_edges.get(tid, []):
        if e.relation in {"implements", "depends_on"}:
            related_ids.add(e.target)
            for e2 in graph.out_edges.get(e.target, []):
                if e2.relation in {"depends_on", "mitigates", "satisfies", "derives"}:
                    related_ids.add(e2.target)

    has_tf = False
    for rid in related_ids:
        rnode = graph.nodes.get(rid)
        if not rnode or is_rejected(rnode):
            continue
        rtype = rnode.get("type")
        if rtype == "IFK" and str(rnode.get("scope", "")).lower() == "global":
            reasons.append(f"global IFK ({rid})")
        if rtype == "DEP" and str(rnode.get("boundary", "external")).lower() == "external":
            reasons.append(f"externt DEP ({rid})")
        if rtype == "RISK" and str(rnode.get("severity", "high")).lower() in {"high", "critical"}:
            reasons.append(f"hög/kritisk RISK ({rid})")
        # Check if any TF verifies/validates this implemented target
        for ie in graph.in_edges.get(rid, []):
            if ie.relation in {"verifies", "validates"}:
                has_tf = True

    if not has_tf:
        reasons.append("saknar kopplat TF")

    # Deduplicate reasons deterministically
    unique_reasons = list(dict.fromkeys(reasons))
    tier = "strong" if unique_reasons else "low"
    if min_tier == "low" and not unique_reasons:
        tier = "low"
    return tier, unique_reasons


def runnable_tasks(graph: MatrixGraph) -> list[tuple[str, str, list[str]]]:
    """Return sorted list of (T-ID, tier, reasons) for ready, unclaimed tasks in active deliveries with no blockers."""
    act_levs = active_deliveries(graph)
    if graph.nodes:
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            if cmd_validate(graph, None):
                return []
    claimed_branches = active_task_branches(graph.root)
    results: list[tuple[str, str, list[str]]] = []
    for nid in sorted(graph.nodes):
        node = graph.nodes[nid]
        if node.get("type") != "T" or is_rejected(node):
            continue
        status = str(node.get("status", "")).lower()
        if status not in READY_TASK_STATUSES:
            continue
        # Must belong to an active (mandated) delivery
        if node.get("delivery") not in act_levs:
            continue
        # Already claimed on an active task/<T-ID>-* git branch
        if nid in claimed_branches:
            continue
        # Direct or inherited blockers (AVV, EP/US/TK hard DEP, unlocked ARK, open BES)
        if inherited_blockers(graph, nid):
            continue
        # All direct hard depends_on must be done
        hard_blocked = False
        for e in graph.out_edges.get(nid, []):
            if e.relation == "depends_on":
                hardness = str(e.meta.get("hardness", "hard")).lower()
                if hardness == "hard":
                    tnode = graph.nodes.get(e.target)
                    if not tnode or (not is_done(tnode) and not is_rejected(tnode)):
                        hard_blocked = True
                        break
        if hard_blocked:
            continue
        tier, reasons = compute_task_tier(graph, nid)
        results.append((nid, tier, reasons))
    return results


def glob_matches(filepath: str, pattern: str) -> bool:
    """Match POSIX relative filepath against glob pattern supporting **."""
    fp = PurePosixPath(filepath).as_posix().lstrip("./")
    pat = PurePosixPath(pattern).as_posix().lstrip("./")
    if "**" not in pat:
        return fnmatch.fnmatchcase(fp, pat)
    # Convert glob with ** to regex
    regex_parts = []
    i = 0
    n = len(pat)
    while i < n:
        if pat[i:i + 3] == "**/":
            regex_parts.append("(?:.*/)?")
            i += 3
        elif pat[i:i + 2] == "**":
            regex_parts.append(".*")
            i += 2
        elif pat[i] == "*":
            regex_parts.append("[^/]*")
            i += 1
        elif pat[i] == "?":
            regex_parts.append("[^/]")
            i += 1
        else:
            regex_parts.append(re.escape(pat[i]))
            i += 1
    return re.fullmatch("".join(regex_parts), fp) is not None


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def cmd_contract(graph: MatrixGraph, _args: argparse.Namespace) -> int:
    try:
        print(extract_contract(graph))
        return 0
    except (FileNotFoundError, ValueError) as exc:
        print(f"FEL: {exc}", file=sys.stderr)
        return 1


def cmd_status(graph: MatrixGraph, _args: argparse.Namespace) -> int:
    proj = graph.config.get("project_name") or graph.config.get("project_id") or "Projekt"
    counts: dict[str, int] = defaultdict(int)
    for n in graph.nodes.values():
        counts[str(n.get("type", "?"))] += 1

    lines = [
        f"# Status · {proj}",
        "",
        f"**Noder:** {len(graph.nodes)} totalt ("
        + ", ".join(f"{k}:{counts[k]}" for k in ("BEH", "FK", "IFK", "ARK", "TK", "BES", "DEP", "RISK", "EP", "US", "TF", "T") if counts[k])
        + ")",
        "",
        "## Leveranser (LEV)",
    ]
    lines.append("Baslinje: " + graph.config.get("baseline","pending") + " · se work.py report")
    levs = sorted(
        (n for n in graph.nodes.values() if n.get("type") == "LEV"),
        key=lambda x: (x.get("order", 999), x["id"]),
    )
    for lev in levs:
        lid = lev["id"]
        us_list = [n for n in graph.nodes.values() if n.get("type") == "US" and n.get("delivery") == lid]
        t_list = [n for n in graph.nodes.values() if n.get("type") == "T" and n.get("delivery") == lid]
        us_done = sum(1 for u in us_list if is_done(u))
        t_done = sum(1 for t in t_list if is_done(t))
        lines.append(
            f"- **{lid}** [{lev.get('status', 'draft')}] {lev.get('title', '')} — "
            f"US: {us_done}/{len(us_list)}, T: {t_done}/{len(t_list)}"
        )

    lines.extend(["", "## Epics (EP)"])
    eps = sorted((n for n in graph.nodes.values() if n.get("type") == "EP"), key=lambda x: x["id"])
    for ep in eps:
        eid = ep["id"]
        us_in_ep = [graph.nodes[e.source] for e in graph.in_edges.get(eid, []) if e.relation == "belongs_to" and e.source in graph.nodes]
        done_us = sum(1 for u in us_in_ep if is_done(u))
        lines.append(f"- **{eid}** [{ep.get('status', 'draft')}] {ep.get('title', '')} — US: {done_us}/{len(us_in_ep)}")

    open_bes = sorted(n["id"] for n in graph.nodes.values() if n.get("type") == "BES" and not is_done(n))
    open_avv = sorted(n["id"] for n in graph.nodes.values() if n.get("type") == "AVV" and str(n.get("status", "open")).lower() in OPEN_AVV_STATUSES)
    open_cr = sorted(n["id"] for n in graph.nodes.values() if n.get("type") == "CR" and not is_done(n))
    open_dep = sorted(n["id"] for n in graph.nodes.values() if n.get("type") == "DEP" and not is_done(n))
    draft_ark = sorted(n["id"] for n in graph.nodes.values() if n.get("type") == "ARK" and not is_done(n))

    lines.extend([
        "",
        "## Öppna styrningsobjekt",
        f"- **Öppna BES:** {', '.join(open_bes) if open_bes else 'Inga'}",
        f"- **Öppna AVV:** {', '.join(open_avv) if open_avv else 'Inga'}",
        f"- **Öppna CR:** {', '.join(open_cr) if open_cr else 'Inga'}",
        f"- **Ej låsta ARK:** {', '.join(draft_ark) if draft_ark else 'Inga'}",
        f"- **Öppna DEP:** {', '.join(open_dep) if open_dep else 'Inga'}",
        "",
        "## Nästa körbara Tasks",
    ])
    nxt = runnable_tasks(graph)
    if not nxt:
        lines.append("- Inga körbara Tasks ännu.")
    else:
        for tid, tier, reasons in nxt[:5]:
            t = graph.nodes[tid]
            rtxt = f" ({', '.join(reasons)})" if reasons else ""
            lines.append(f"- **{tid}** [{tier}] {t.get('title', '')}{rtxt}")

    print("\n".join(lines))
    return 0


def cmd_context(graph: MatrixGraph, args: argparse.Namespace) -> int:
    if args.phase != "arch":
        print(f"FEL: Okänd fas '{args.phase}'. Stödda faser: arch", file=sys.stderr)
        return 1

    domain = args.domain
    lines = [
        f"# Arkitektur- och driftunderlag · {graph.config.get('project_name', 'Projekt')}"
        + (f" (domän: {domain})" if domain else " (alla domäner)"),
        "",
        BACKEND_OPS_CHECKLIST.strip(),
        "",
    ]

    def match_domain(n: dict[str, Any]) -> bool:
        if not domain:
            return True
        if n.get("type") == "IFK" and str(n.get("scope", "")).lower() == "global":
            return True
        return str(n.get("domain", "")).lower() == domain.lower()

    for section_title, ntype in [
        ("Behov (BEH)", "BEH"),
        ("Funktionella krav (FK)", "FK"),
        ("Icke-funktionella krav (IFK)", "IFK"),
        ("Befintlig arkitektur (ARK)", "ARK"),
        ("Tekniska krav (TK)", "TK"),
        ("Bindande beslut (BES)", "BES"),
        ("Externa/interna beroenden (DEP)", "DEP"),
        ("Kända risker (RISK)", "RISK"),
    ]:
        items = sorted(
            (n for n in graph.nodes.values() if n.get("type") == ntype and (match_domain(n) or ntype in {"BES", "DEP", "RISK"})),
            key=lambda x: x["id"],
        )
        if not items:
            continue
        lines.append(f"## {section_title}")
        for n in items:
            extra = ""
            if ntype == "RISK" and n.get("severity"):
                extra = f" [{n['severity']}]"
            elif ntype == "DEP" and n.get("hardness"):
                extra = f" [{n.get('boundary', 'external')}/{n['hardness']}]"
            lines.append(f"- **{n['id']}** ({n.get('status', 'draft')}){extra} {n.get('title', '')}: {n.get('summary', '')}")
        lines.append("")

    print("\n".join(lines))
    return 0


def cmd_plan(graph: MatrixGraph, args: argparse.Namespace) -> int:
    delivery_filter = args.delivery
    plan_types = {"EP", "US", "TK", "T"}
    selected: set[str] = set()
    for nid, node in graph.nodes.items():
        if node.get("type") not in plan_types or is_rejected(node):
            continue
        if delivery_filter:
            if node.get("delivery") == delivery_filter:
                selected.add(nid)
            elif node.get("type") == "EP":
                # Include EP if any non-rejected US in this delivery belongs to it
                if any(
                    e.relation == "belongs_to"
                    and not is_rejected(graph.nodes.get(e.source))
                    and graph.nodes.get(e.source, {}).get("delivery") == delivery_filter
                    for e in graph.in_edges.get(nid, [])
                ):
                    selected.add(nid)
        else:
            selected.add(nid)

    # Build hard dependency DAG among selected nodes (plus external DEP status)
    hard_deps: dict[str, set[str]] = {nid: set() for nid in selected}
    soft_deps: dict[str, set[str]] = {nid: set() for nid in selected}
    ext_blockers: dict[str, list[str]] = defaultdict(list)

    act_levs = active_deliveries(graph)
    claimed_branches = active_task_branches(graph.root)
    for nid in selected:
        for e in graph.out_edges.get(nid, []):
            if e.relation != "depends_on":
                continue
            hardness = str(e.meta.get("hardness", "hard")).lower()
            if e.target in selected:
                if hardness == "hard":
                    hard_deps[nid].add(e.target)
                else:
                    soft_deps[nid].add(e.target)
            else:
                tnode = graph.nodes.get(e.target)
                if is_rejected(tnode):
                    continue
                if hardness == "hard" and (not tnode or not is_done(tnode)):
                    ext_blockers[nid].append(e.target)
                elif hardness == "soft" and (not tnode or not is_done(tnode)):
                    soft_deps[nid].add(e.target)
        # Inherit unresolved hard blockers & open AVVs (EP -> US -> T, TK -> T)
        for blk_id in inherited_blockers(graph, nid):
            if blk_id not in selected:
                ext_blockers[nid].append(blk_id)
        # Distinguish planned T in draft delivery or already claimed on a task/ branch
        node = graph.nodes[nid]
        if node.get("type") == "T" and not is_done(node):
            deliv = node.get("delivery")
            if deliv not in act_levs:
                deliv_status = graph.nodes.get(deliv, {}).get("status", "saknas") if deliv else "saknas"
                ext_blockers[nid].append(f"inaktiv leverans ({deliv or 'ingen'} [{deliv_status}])")
            if nid in claimed_branches:
                ext_blockers[nid].append(f"pågående gren (task/{nid}-*)")

    # Kahn's algorithm in waves (topological layers)
    in_deg = {nid: len(hard_deps[nid]) for nid in selected}
    dependents: dict[str, list[str]] = defaultdict(list)
    for nid, deps in hard_deps.items():
        for d in deps:
            dependents[d].append(nid)

    waves: list[list[str]] = []
    remaining = set(selected)
    while remaining:
        wave = sorted(nid for nid in remaining if in_deg[nid] == 0)
        if not wave:
            break  # cycle detected
        waves.append(wave)
        for nid in wave:
            remaining.remove(nid)
            for dep_of in dependents[nid]:
                in_deg[dep_of] -= 1

    # Critical path (longest chain in hard_deps DAG)
    memo_depth: dict[str, tuple[int, list[str]]] = {}

    def longest_chain(nid: str, visiting: set[str]) -> tuple[int, list[str]]:
        if nid in memo_depth:
            return memo_depth[nid]
        if nid in visiting:
            return (0, [nid])
        visiting.add(nid)
        best_len = 0
        best_path: list[str] = []
        for dep in sorted(hard_deps.get(nid, set())):
            dlen, dpath = longest_chain(dep, visiting)
            if dlen > best_len:
                best_len = dlen
                best_path = dpath
        visiting.remove(nid)
        res = (best_len + 1, best_path + [nid])
        memo_depth[nid] = res
        return res

    crit_path: list[str] = []
    for nid in sorted(selected):
        _, path = longest_chain(nid, set())
        if len(path) > len(crit_path):
            crit_path = path

    header = f"# Byggplan · {delivery_filter}" if delivery_filter else "# Byggplan · Alla leveranser"
    lines = [header, ""]

    if remaining:
        lines.append(f"**VARNING:** Cykel upptäckt bland noder: {', '.join(sorted(remaining))}")
        lines.append("")

    runnable_ids = []
    blocked_ids = []
    for nid in sorted(selected):
        if is_done(graph.nodes[nid]):
            continue
        unresolved_hard = [d for d in sorted(hard_deps[nid]) if not is_done(graph.nodes[d])] + sorted(set(ext_blockers[nid]))
        if unresolved_hard:
            blocked_ids.append((nid, unresolved_hard))
        else:
            runnable_ids.append(nid)

    lines.append("## Kritisk linje (längsta hårda beroendekedja)")
    lines.append(" -> ".join(crit_path) if crit_path else "_Ingen beroendekedja._")
    lines.append("")

    lines.append("## Topologiska byggvågor (parallella spår)")
    for idx, wave in enumerate(waves, start=1):
        lines.append(f"### Våg {idx}")
        for nid in wave:
            node = graph.nodes[nid]
            blk = sorted(set(ext_blockers[nid]))
            blk_str = f" · Blockerad av: {', '.join(blk)}" if blk else ""
            sft = sorted(soft_deps[nid])
            sft_str = f" · Mjukt beroende: {', '.join(sft)}" if sft else ""
            lines.append(f"- **{nid}** [{node.get('status', 'draft')}] {node.get('title', '')}{blk_str}{sft_str}")
        lines.append("")

    lines.append("## Sammanfattning: Körbara vs Blockerade")
    lines.append(f"- **Körbara spår ({len(runnable_ids)}):** {', '.join(runnable_ids) if runnable_ids else 'Inga'}")
    lines.append(f"- **Blockerade spår ({len(blocked_ids)}):**")
    for nid, reasons in blocked_ids:
        lines.append(f"  - `{nid}` väntar på: {', '.join(reasons)}")

    print("\n".join(lines))
    return 0 if not remaining else 1


def cmd_next(graph: MatrixGraph, _args: argparse.Namespace) -> int:
    nxt = runnable_tasks(graph)
    lines = ["# Nästa körbara Tasks", ""]
    if not nxt:
        lines.append("Inga körbara Tasks tillgängliga (antingen saknas Tasks eller så är alla blockerade/klara).")
        print("\n".join(lines))
        return 0

    lines.append("| Task | Leverans | Tier | Motivering | Verifiering |")
    lines.append("|---|---|---|---|---|")
    for tid, tier, reasons in nxt:
        node = graph.nodes[tid]
        deliv = node.get("delivery", "-")
        rtxt = ", ".join(reasons) if reasons else "isolerad modul med TF"
        vcmd = node.get("verify_cmd") or "-"
        lines.append(f"| **{tid}** · {node.get('title', '')} | {deliv} | `{tier}` | {rtxt} | `{vcmd}` |")

    print("\n".join(lines))
    return 0


def _build_block1(graph: MatrixGraph) -> str:
    """Deterministic static project prefix (identical across slice calls, zero timestamps)."""
    contract = extract_contract(graph)
    global_ifks = sorted(
        (n for n in graph.nodes.values() if n.get("type") == "IFK" and str(n.get("scope", "")).lower() == "global"),
        key=lambda x: x["id"],
    )
    locked_arks = sorted(
        (n for n in graph.nodes.values() if n.get("type") == "ARK" and str(n.get("status", "")).lower() in {"approved", "locked"}),
        key=lambda x: x["id"],
    )

    lines = [
        "# BLOCK 1 · STATISKT PROJEKTPREFIX",
        "",
        contract,
        "",
        "## Globala icke-funktionella krav (IFK)",
    ]
    if global_ifks:
        for n in global_ifks:
            lines.append(f"- **{n['id']}** [{n.get('status', 'draft')}] {n.get('title', '')}: {n.get('summary', '')}")
    else:
        lines.append("- Inga globala IFK registrerade.")

    lines.extend(["", "## Låsta arkitekturbeslut (ARK)"])
    if locked_arks:
        for n in locked_arks:
            lines.append(f"- **{n['id']}** [{n.get('status', 'approved')}] {n.get('title', '')}: {n.get('summary', '')}")
    else:
        lines.append("- Inga låsta ARK ännu (arkitektur är i utkast/beslutsfas).")

    return "\n".join(lines)


def _format_node_brief(node: dict[str, Any]) -> str:
    return f"- **{node['id']}** ({node.get('type')}, {node.get('status', 'draft')}) {node.get('title', '')}: {node.get('summary', '')}"


def _collect_ancestors(graph: MatrixGraph, start_id: str) -> list[str]:
    """Collect upward traceability nodes (BEH, FK, IFK, US, EP, TK, ARK)."""
    visited: set[str] = set()
    queue: deque[str] = deque([start_id])
    while queue:
        cur = queue.popleft()
        for e in graph.out_edges.get(cur, []):
            if e.relation in {"implements", "derives", "satisfies", "belongs_to", "verifies", "validates"}:
                if e.target in graph.nodes and e.target not in visited:
                    visited.add(e.target)
                    queue.append(e.target)
    return sorted(visited)


def _git_diff_text(root: Path, base: str = "origin/main") -> str:
    try:
        proc = subprocess.run(
            ["git", "diff", f"{base}...HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
        proc2 = subprocess.run(
            ["git", "diff"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc2.returncode == 0 and proc2.stdout.strip():
            return proc2.stdout.strip()
    except OSError:
        pass
    return ""


def cmd_slice(graph: MatrixGraph, args: argparse.Namespace) -> int:
    nid = args.id
    if nid not in graph.nodes:
        print(f"FEL: Okänt ID '{nid}'.", file=sys.stderr)
        return 1

    profile = args.profile
    node = graph.nodes[nid]

    try:
        block1 = _build_block1(graph)
    except (FileNotFoundError, ValueError) as exc:
        print(f"FEL: {exc}", file=sys.stderr)
        return 1

    b2: list[str] = [
        f"# BLOCK 2 · UPPGIFTSSPECIFIKT UTSNITT ({nid} · profil: {profile})",
        "",
        f"## Fokusnod: {nid} · {node.get('title', '')}",
        f"- **Typ:** `{node.get('type')}` | **Status:** `{node.get('status', 'draft')}`"
        + (f" | **Leverans:** `{node['delivery']}`" if node.get("delivery") else ""),
        f"- **Sammanfattning:** {node.get('summary', '')}",
    ]
    if node.get("ac"):
        b2.append("- **Acceptansvillkor (AC):**")
        for ac in node["ac"]:
            b2.append(f"  - {ac}")
    if node.get("write_scope"):
        b2.append("- **write_scope:** " + ", ".join(f"`{p}`" for p in node["write_scope"]))
    if node.get("read_refs"):
        b2.append("- **read_refs:** " + ", ".join(f"`{p}`" for p in node["read_refs"]))
    if node.get("verify_cmd"):
        b2.append(f"- **verify_cmd:** `{node['verify_cmd']}`")
    if node.get("refs"):
        b2.append("- **refs:** " + ", ".join(f"`{p}`" for p in node["refs"]))
    b2.append("")

    # Direct neighbors (excluding rejected nodes)
    direct_targets = sorted({
        e.target for e in graph.out_edges.get(nid, [])
        if e.target in graph.nodes and not is_rejected(graph.nodes[e.target])
    })
    own_tfs = {
        e.source for e in graph.in_edges.get(nid, [])
        if e.relation in {"verifies", "validates"}
        and e.source in graph.nodes
        and not is_rejected(graph.nodes[e.source])
    }
    target_tfs: set[str] = set()
    # For Tasks (T), also pull TFs verifying/validating implemented targets (US/TK/FK/IFK)
    if node.get("type") == "T" or not own_tfs:
        for dt in direct_targets:
            for e in graph.in_edges.get(dt, []):
                if (
                    e.relation in {"verifies", "validates"}
                    and e.source in graph.nodes
                    and not is_rejected(graph.nodes[e.source])
                ):
                    target_tfs.add(e.source)

    node_delivery = node.get("delivery")
    direct_tfs_set = own_tfs | target_tfs
    if node_delivery:
        # Keep TFs matching this delivery (or without a delivery tag) across all profiles
        scoped = {
            t for t in direct_tfs_set
            if graph.nodes[t].get("delivery") in {None, node_delivery}
        }
        if scoped:
            direct_tfs_set = scoped
    direct_tfs = sorted(direct_tfs_set | linked(graph,nid,"test_refs"))

    # Indirectly relevant non-rejected TKs discovered via:
    # 1) delivery-scoped TF intersection (TF --verifies--> TK)
    # 2) direct TK --satisfies--> US
    # 3) fallback: TK --satisfies--> FK <--derives-- US (only when 1+2 yield none in lean, or always in deep),
    #    excluding TKs whose verifying TFs all belong to other deliveries when node_delivery is set.
    def _tk_belongs_only_to_other_deliveries(tk_id: str) -> bool:
        if not node_delivery:
            return False
        tk_tf_delivs = {
            graph.nodes[e.source].get("delivery")
            for e in graph.in_edges.get(tk_id, [])
            if e.relation == "verifies"
            and graph.nodes.get(e.source, {}).get("type") == "TF"
            and not is_rejected(graph.nodes.get(e.source))
            and graph.nodes[e.source].get("delivery") is not None
        }
        return bool(tk_tf_delivs) and node_delivery not in tk_tf_delivs

    indirect_tks: set[str] = {
        e.target for tf_id in direct_tfs
        for e in graph.out_edges.get(tf_id, [])
        if e.relation == "verifies"
        and graph.nodes.get(e.target, {}).get("type") == "TK"
        and not is_rejected(graph.nodes.get(e.target))
    }
    us_targets = [t for t in [nid, *direct_targets] if graph.nodes[t].get("type") == "US"]
    for uid in us_targets:
        for e in graph.in_edges.get(uid, []):
            if (
                e.relation == "satisfies"
                and graph.nodes.get(e.source, {}).get("type") == "TK"
                and not is_rejected(graph.nodes.get(e.source))
                and not _tk_belongs_only_to_other_deliveries(e.source)
            ):
                indirect_tks.add(e.source)

    if profile == "deep" or not indirect_tks:
        for uid in us_targets:
            for de in graph.out_edges.get(uid, []):
                if de.relation == "derives" and graph.nodes.get(de.target, {}).get("type") == "FK":
                    for se in graph.in_edges.get(de.target, []):
                        if (
                            se.relation == "satisfies"
                            and graph.nodes.get(se.source, {}).get("type") == "TK"
                            and not is_rejected(graph.nodes.get(se.source))
                            and not _tk_belongs_only_to_other_deliveries(se.source)
                        ):
                            indirect_tks.add(se.source)

    effective_targets = sorted(set(direct_targets) | indirect_tks)

    direct_bes = sorted({
        e.source for t in [nid, *effective_targets]
        for e in graph.in_edges.get(t, [])
        if e.relation == "decides"
        and e.source in graph.nodes
        and not is_rejected(graph.nodes[e.source])
    })

    inh_blockers = inherited_blockers(graph, nid)
    if node.get("type") == "T":
        consumers = module_users(graph,nid)
        if consumers:
            b2.append("Delade moduler · kontrollera även " + ", ".join(consumers))
        if inh_blockers:
            b2.append("P0 · blockerare: " + ", ".join(inh_blockers))
    related_risks_set = {
        e.target for src in [nid, *effective_targets, *direct_tfs]
        for e in graph.out_edges.get(src, [])
        if e.relation == "mitigates" and graph.nodes.get(e.target, {}).get("type") == "RISK"
    }
    # Also include RISK nodes bound via RISK --affects--> any relevant target
    for tgt in [nid, *effective_targets]:
        for e in graph.in_edges.get(tgt, []):
            if e.relation == "affects" and graph.nodes.get(e.source, {}).get("type") == "RISK":
                related_risks_set.add(e.source)
    related_risks = sorted(related_risks_set)

    if profile == "lean":
        reqs = [graph.nodes[t] for t in effective_targets if graph.nodes[t].get("type") in {"FK", "IFK", "US", "TK", "ARK"}]
        if reqs:
            b2.append("## Direkt kopplade krav och TK")
            for r in reqs:
                b2.append(_format_node_brief(r))
                if r.get("type") == "US":
                    for ac in r.get("ac") or []:
                        b2.append(f"  - AC: {ac}")
            b2.append("")
        if inh_blockers or related_risks:
            b2.append("## Ärvda blockerare och risker (DEP / AVV / RISK)")
            for bid in inh_blockers:
                if bid in graph.nodes:
                    b2.append(_format_node_brief(graph.nodes[bid]))
            for rid in related_risks:
                if rid not in inh_blockers and rid in graph.nodes:
                    b2.append(_format_node_brief(graph.nodes[rid]))
            b2.append("")
        if direct_bes:
            b2.append("## Berörda beslut (BES)")
            b2.extend(_format_node_brief(graph.nodes[b]) for b in direct_bes)
            b2.append("")
        if direct_tfs:
            b2.append("## Kopplade testfall (TF)")
            b2.extend(_format_node_brief(graph.nodes[t]) for t in direct_tfs)
            b2.append("")

    elif profile == "deep":
        ancestors = sorted(
            aid for aid in (set(_collect_ancestors(graph, nid)) | indirect_tks)
            if not is_rejected(graph.nodes.get(aid))
        )
        b2.append("## Full spårbarhetsgren uppåt (inkl. kopplade TK)")
        if ancestors:
            for aid in ancestors:
                anode = graph.nodes[aid]
                b2.append(_format_node_brief(anode))
                if anode.get("type") == "US":
                    for ac in anode.get("ac") or []:
                        b2.append(f"  - AC: {ac}")
        else:
            b2.append("- Inga uppströmsnoder.")
        b2.append("")

        # 1-2 hops of dependencies, DEP, RISK, BES, AVV
        hop_nodes: set[str] = set(inh_blockers) | set(related_risks)
        frontier = {nid, *ancestors, *direct_tfs}
        for _ in range(2):
            nxt_f: set[str] = set()
            for cur in frontier:
                for e in graph.out_edges.get(cur, []):
                    if e.relation in {"depends_on", "mitigates"} and e.target in graph.nodes and not is_rejected(graph.nodes[e.target]):
                        hop_nodes.add(e.target)
                        nxt_f.add(e.target)
                for e in graph.in_edges.get(cur, []):
                    if e.relation in {"decides", "blocks", "amends", "affects"} and e.source in graph.nodes and not is_rejected(graph.nodes[e.source]):
                        hop_nodes.add(e.source)
            frontier = nxt_f

        for title, types in [
            ("Beroenden & Risker (DEP / RISK)", {"DEP", "RISK"}),
            ("Beslutshistorik (BES)", {"BES"}),
            ("Avvikelser & Ändringsbegäran (AVV / CR)", {"AVV", "CR"}),
        ]:
            subset = sorted(h for h in hop_nodes if graph.nodes[h].get("type") in types)
            if subset:
                b2.append(f"## {title}")
                b2.extend(_format_node_brief(graph.nodes[h]) for h in subset)
                b2.append("")
        if direct_tfs:
            b2.append("## Kopplade testfall (TF)")
            b2.extend(_format_node_brief(graph.nodes[t]) for t in direct_tfs)
            b2.append("")

    elif profile == "review":
        ancestors = [a for a in _collect_ancestors(graph, nid) if not is_rejected(graph.nodes.get(a))]
        review_nodes = [
            graph.nodes[a] for a in ancestors
            if graph.nodes[a].get("type") in {"BEH", "FK", "IFK", "US"}
        ]
        b2.append("## Kravunderlag för oberoende granskning (utan utförarresonemang)")
        if review_nodes:
            for rn in review_nodes:
                b2.append(_format_node_brief(rn))
                for ac in rn.get("ac") or []:
                    b2.append(f"  - AC: {ac}")
        else:
            b2.append("- Inga uppströms BEH/FK/IFK/US.")
        b2.append("")
        b2.append("## Testfall att verifiera (TF)")
        if direct_tfs:
            b2.extend(_format_node_brief(graph.nodes[t]) for t in direct_tfs)
        else:
            b2.append("- Inga kopplade TF.")
        b2.append("")
        diff_text = _git_diff_text(graph.root, args.base)
        b2.append("## Aktuell git diff")
        if diff_text:
            b2.append("```diff")
            b2.append(diff_text)
            b2.append("```")
        else:
            b2.append("_Ingen git diff detekterad mot basen._")
        b2.append("")

    block2 = "\n".join(b2)
    output = block1 + "\n\n---\n\n" + block2
    block1_tokens = estimate_tokens(block1)
    block2_tokens = estimate_tokens(block2)
    tokens = estimate_tokens(output)

    footer = [f"\n---\n**Tokenuppskattning:** ~{tokens} tokens (Block 1: ~{block1_tokens}, Block 2: ~{block2_tokens})"]
    lean_max = graph.token_budgets.get("lean_slice_max", 2500)
    if profile == "lean" and block2_tokens > lean_max:
        footer.append(
            f"**VARNING:** `--profile lean`-utsnittet (Block 2: ~{block2_tokens} tokens) överskrider budgeten ({lean_max} tokens). "
            "Överväg att dela upp uppgiften före kodning."
        )

    print(output + "\n".join(footer))
    return 0


def cmd_impact(graph: MatrixGraph, args: argparse.Namespace) -> int:
    start_id = args.id
    if start_id not in graph.nodes:
        print(f"FEL: Okänt ID '{start_id}'.", file=sys.stderr)
        return 1

    if graph.nodes[start_id]["type"] == "T":
        print("Kontrollera även:", ", ".join(module_users(graph,start_id)) or "–")
    for tid in sorted(incoming(graph,start_id,"test_refs")):
        print("Testreferens",tid,"blockerare",", ".join(inherited_blockers(graph,tid)) or "–")
    # Downstream traversal (core BFS):
    # - incoming edges where child points UP to parent: derives, satisfies, implements, verifies, validates,
    #   evidences, accepts, depends_on, belongs_to, mitigates
    # - outgoing edges where governing node impacts target: decides (BES->target), amends (CR->target), blocks (AVV->target)
    upward_relations = {
        "derives", "satisfies", "implements", "verifies", "validates",
        "evidences", "accepts", "depends_on", "belongs_to", "mitigates",
    }
    forward_impact_relations = {"decides", "amends", "blocks"}

    visited: dict[str, int] = {start_id: 0}
    queue: deque[str] = deque([start_id])
    while queue:
        cur = queue.popleft()
        dist = visited[cur]
        for e in graph.in_edges.get(cur, []):
            if e.relation in upward_relations and e.source in graph.nodes and e.source not in visited:
                visited[e.source] = dist + 1
                queue.append(e.source)
        for e in graph.out_edges.get(cur, []):
            if e.relation in forward_impact_relations and e.target in graph.nodes and e.target not in visited:
                visited[e.target] = dist + 1
                queue.append(e.target)

    if graph.nodes[start_id]['type']=='TF':
        for tid in incoming(graph,start_id,'test_refs'):
            visited.setdefault(tid,1)
            for ev in incoming(graph,tid,'evidences'):
                visited.setdefault(ev,2)

    # Non-transitive 1-hop RISK.affects pointing to start_id (avoids bouncing through RISK to unrelated subgraphs)
    for e in graph.in_edges.get(start_id, []):
        if e.relation == "affects" and graph.nodes.get(e.source, {}).get("type") == "RISK":
            visited.setdefault(e.source, 1)

    # Non-transitive 1-hop extension 1:
    # affected TF --validates--> US, then US <--implements-- T <--evidences-- EV and US/EP/LEV <--accepts-- ACC
    tf_validated_us: list[tuple[str, int]] = []
    for nid, dist in list(visited.items()):
        if graph.nodes[nid].get("type") != "TF":
            continue
        for e in graph.out_edges.get(nid, []):
            if e.relation == "validates" and graph.nodes.get(e.target, {}).get("type") == "US":
                if e.target not in visited and not is_rejected(graph.nodes[e.target]):
                    tf_validated_us.append((e.target, dist + 1))
    for uid, udist in tf_validated_us:
        visited.setdefault(uid, udist)

    for nid, dist in list(visited.items()):
        ntype = graph.nodes[nid].get("type")
        if ntype == "US":
            for e in graph.in_edges.get(nid, []):
                if e.relation == "implements" and graph.nodes.get(e.source, {}).get("type") == "T":
                    if e.source not in visited and not is_rejected(graph.nodes[e.source]):
                        visited[e.source] = dist + 1
                    for ev_e in graph.in_edges.get(e.source, []):
                        if ev_e.relation == "evidences" and graph.nodes.get(ev_e.source, {}).get("type") == "EV":
                            if ev_e.source not in visited and not is_rejected(graph.nodes[ev_e.source]):
                                visited[ev_e.source] = dist + 2
        if ntype in {"US", "EP", "LEV"}:
            for ae in graph.in_edges.get(nid, []):
                if ae.relation == "accepts" and graph.nodes.get(ae.source, {}).get("type") == "ACC":
                    if ae.source not in visited and not is_rejected(graph.nodes[ae.source]):
                        visited[ae.source] = dist + 1

    # Non-transitive 1-hop extension 2 (potential impact for TK/ARK and downstream TKs):
    # TK/ARK --satisfies--> FK / non-global IFK <--derives-- US (excluding already-direct or rejected US)
    potential_us: set[str] = set()
    snode = graph.nodes[start_id]
    if snode.get("type") in {"TK", "ARK"}:
        sat_sources = {start_id}
        sat_sources.update(
            nid for nid in visited
            if graph.nodes[nid].get("type") == "TK" and not is_rejected(graph.nodes[nid])
        )
        for src_id in sat_sources:
            for e in graph.out_edges.get(src_id, []):
                if e.relation != "satisfies" or e.target not in graph.nodes:
                    continue
                tnode = graph.nodes[e.target]
                ttype = tnode.get("type")
                if ttype == "FK" or (ttype == "IFK" and str(tnode.get("scope", "")).lower() != "global"):
                    for de in graph.in_edges.get(e.target, []):
                        if de.relation == "derives" and graph.nodes.get(de.source, {}).get("type") == "US":
                            if de.source not in visited and not is_rejected(graph.nodes[de.source]):
                                potential_us.add(de.source)

    affected = [(nid, d) for nid, d in visited.items() if nid != start_id]
    affected.sort(key=lambda x: (x[1], x[0]))

    lines = [
        f"# Konsekvensanalys (impact) · {start_id}",
        f"**Startnod:** `{start_id}` ({snode.get('type')}) — {snode.get('title', '')}",
        f"**Direkt påverkade noder:** {len(affected)}"
        + (f" · **Potentiellt påverkade US:** {len(potential_us)}" if potential_us else ""),
        "",
    ]

    by_type: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for nid, dist in affected:
        by_type[str(graph.nodes[nid].get("type", "?"))].append((nid, dist))

    reverify = [nid for nid, _ in affected if graph.nodes[nid].get("type") in {"T", "EV", "ACC"}]
    if reverify:
        lines.append("## Bör omverifieras / omprövas (T / EV / ACC)")
        for nid in sorted(reverify):
            n = graph.nodes[nid]
            lines.append(f"- **{nid}** [{n.get('status', 'draft')}] {n.get('title', '')}")
        lines.append("")

    if affected:
        lines.append("## Direkt påverkade noder per typ")
        for ntype in sorted(by_type):
            items = ", ".join(f"`{nid}` (avstånd {d})" for nid, d in by_type[ntype])
            lines.append(f"- **{ntype} ({len(by_type[ntype])}):** {items}")
    else:
        lines.append("_Inga direkt påverkade noder._")

    if potential_us:
        lines.extend([
            "",
            "## Potentiellt påverkade Stories (kräver bedömning)",
            "- **US (" + str(len(potential_us)) + "):** " + ", ".join(f"`{uid}`" for uid in sorted(potential_us)),
        ])

    print("\n".join(lines))
    return 0


def cmd_check_scope(graph: MatrixGraph, args: argparse.Namespace) -> int:
    tid = args.task_id
    if tid not in graph.nodes:
        print(f"FEL: Okänd Task '{tid}'.", file=sys.stderr)
        return 1
    node = graph.nodes[tid]
    if node.get("type") != "T":
        print(f"FEL: '{tid}' har typ '{node.get('type')}', förväntade 'T'.", file=sys.stderr)
        return 1

    write_scope = node.get("write_scope") or []
    if not write_scope:
        print(f"FEL: Task '{tid}' saknar write_scope.", file=sys.stderr)
        return 1

    base = args.base
    changed_set: set[str] = set()
    git_cmds = [
        (["git", "diff", "--name-only", "-z", f"{base}...HEAD"], True),
        (["git", "diff", "--name-only", "-z", "HEAD"], False),
        (["git", "ls-files", "--others", "--exclude-standard", "-z"], False),
    ]
    for cmd, required in git_cmds:
        proc = subprocess.run(
            cmd,
            cwd=graph.root,
            capture_output=True,
            check=False,
        )
        if proc.returncode != 0:
            if required:
                err_msg = proc.stderr.decode("utf-8", errors="replace").strip()
                print(f"FEL: {' '.join(cmd)} misslyckades: {err_msg}", file=sys.stderr)
                return 1
            continue
        for p in proc.stdout.split(b"\0"):
            if p:
                changed_set.add(p.decode("utf-8", errors="replace"))

    changed_files = sorted(changed_set)

    violations: list[str] = []
    for f in changed_files:
        if not any(glob_matches(f, pat) for pat in write_scope):
            violations.append(f"Utanför write_scope: {f}")

    # Verify no production code imports from spikes/
    spike_violations: list[str] = []
    code_exts = {".py", ".js", ".ts", ".jsx", ".tsx", ".mjs", ".cjs", ".html"}
    non_prod_roots = {"spikes", "tests", "docs", "matrix", "tools", ".git", ".github"}
    for path in sorted(graph.root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in code_exts:
            continue
        rel = path.relative_to(graph.root)
        if rel.parts and rel.parts[0] in non_prod_roots:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for pat in SPIKE_IMPORT_PATTERNS:
            if pat.search(text):
                spike_violations.append(f"Förbjuden import från spikes/ i produktionskod: {rel.as_posix()}")
                break

    if violations or spike_violations:
        print(f"BLOCKERAD: SCOPE-KONTROLL MISSLYCKADES för {tid}")
        for v in violations:
            print(f"- {v}")
        for sv in spike_violations:
            print(f"- {sv}")
        return 1

    print(f"OK: {tid} klarade check-scope ({len(changed_files)} ändrade filer inom write_scope, inga spikes/-importer).")
    return 0


def linked(g, obj, rel):
    return {e.target for e in g.out_edges.get(obj, []) if e.relation == rel}


def incoming(g, obj, rel):
    return {e.source for e in g.in_edges.get(obj, []) if e.relation == rel
            and not is_rejected(g.nodes.get(e.source))}


def portfolio(g, kind, delivery=None):
    return sorted(k for k, n in g.nodes.items() if n['type'] == kind and
                  not is_rejected(n) and (delivery is None or n.get('delivery') == delivery))


def baseline_gaps(g):
    gaps = []
    for kind in ('BEH', 'FK', 'IFK', 'ARK', 'TK', 'EP', 'RISK', 'TF', 'US', 'T'):
        if not portfolio(g, kind):
            gaps.append('saknar ' + kind)
    for uid in portfolio(g, 'US'):
        us = g.nodes[uid]
        lid = us.get('delivery')
        tasks = incoming(g, uid, 'implements') & set(portfolio(g, 'T', lid))
        cases = incoming(g, uid, 'validates') & set(portfolio(g, 'TF', lid))
        refs = {f for t in tasks for f in linked(g, t, 'test_refs')}
        if not (lid and us.get('ac') and us.get('belongs_to') and tasks and cases & refs):
            gaps.append(uid + ' saknar komplett EP/AC/T/TF-kedja')
    for tid in portfolio(g, 'T'):
        task = g.nodes[tid]
        if not all(task.get(x) for x in ('implements','write_scope','read_refs','verify_cmd')):
            gaps.append(tid + ' saknar genomförandeplan')
        if not is_bootstrap_delivery(g.nodes.get(task.get('delivery'))) and not linked(g, tid, 'test_refs'):
            gaps.append(tid + ' saknar testfall')
    return gaps


def gates(g):
    errors = []
    active = active_deliveries(g)
    if len(active) > 1:
        errors.append('G1: flera aktiva byggmandat')
    products = [k for k in portfolio(g,'LEV') if not is_bootstrap_delivery(g.nodes[k])]
    if any(g.nodes[k]['status'] != 'draft' for k in products) or g.config.get('baseline') == 'approved':
        errors.extend('G0: ' + x for x in baseline_gaps(g))
    for k in portfolio(g,'LEV'):
        lev = g.nodes[k]
        phase = lev['status']
        tasks, stories, cases = [portfolio(g, t, k) for t in ('T','US','TF')]
        boot = is_bootstrap_delivery(lev)
        if boot and (k != 'LEV-00' or stories or any(g.nodes[t].get('kind') != 'scaffold' for t in tasks)):
            errors.append(k + ' G0: otillåtet bootstrap-undantag')
        if not boot and phase == 'active' and (g.config.get('baseline') != 'approved' or not g.config.get('baseline_ref')):
            errors.append(k + ' G1: aktiv leverans saknar godkänd baslinje')
        if phase != 'draft' and (not tasks or (not boot and not (stories and cases))):
            errors.append(k + ' G1: ofullständig leverans')
        if phase in ('awaiting_acceptance','accepted','done'):
            pending = [i for i in tasks+stories+cases if not is_done(g.nodes[i]) or inherited_blockers(g,i)]
            if pending:
                errors.append(k + ' G4: kvarstår ' + ', '.join(pending))
        if not boot and phase in ('accepted','done'):
            if not any(g.nodes[i]['status']=='approved' and g.nodes[i].get('decision_ref')
                       for i in incoming(g,k,'accepts')):
                errors.append(k + ' G4: saknar produktägarens ACC med beslutsreferens')
            if phase == 'done' and not lev.get('release_ref'):
                errors.append(k + ' G5: saknar release_ref')
    for tid in portfolio(g,'T'):
        t = g.nodes[tid]
        if not is_bootstrap_delivery(g.nodes.get(t.get('delivery'))):
            if t['status'] in ('ready','in_progress') and t.get('delivery') in active:
                if g.config.get('baseline') != 'approved' or not g.config.get('baseline_ref'):
                    errors.append(tid+' G1: baslinjen väntar på beslut')
            for f in linked(g,tid,'test_refs'):
                if is_rejected(g.nodes.get(f)) or g.nodes.get(f,{}).get('delivery') != t.get('delivery'):
                    errors.append(tid+' G1: fel testomfattning '+f)
    for oid in portfolio(g,'T') + portfolio(g,'TF') + portfolio(g,'US'):
        n = g.nodes[oid]
        if n['type'] in ('US','TF','T') and g.nodes.get(n.get('delivery'),{}).get('type') != 'LEV':
            errors.append(oid + ' G0: saknar giltig leverans')
        if n['status'] != 'done':
            continue
        if inherited_blockers(g,oid):
            errors.append(oid+' G2: blockerad')
        if n['type']=='T':
            for fid in linked(g,oid,'test_refs'):
                if not any(g.nodes[e].get('result')=='pass' and g.nodes[e].get('status')=='verified'
                           and g.nodes[e].get('revision') and g.nodes[e].get('review_ref')
                           and g.nodes[e].get('delivery') == n.get('delivery')
                           for e in incoming(g,fid,'evidences')):
                    errors.append(oid+' G2: saknar verifierat utfall för '+fid)
        if n['type']=='US':
            tasks = incoming(g,oid,'implements') & set(portfolio(g,'T'))
            cases = incoming(g,oid,'validates')
            if not tasks or not cases or not all(is_done(g.nodes[i]) for i in tasks|cases):
                errors.append(oid+' G3: saknar avslutade Tasks eller prov')
        else:
            evidence = [g.nodes[e] for e in incoming(g,oid,'evidences')]
            if not any(e['status']=='verified' and e.get('revision') and e.get('result')=='pass'
                       and e.get('review_ref') and e.get('delivery')==n.get('delivery') for e in evidence):
                errors.append(oid+' G2: saknar godkänd EV med revision och granskning')
    for eid in portfolio(g,'EV'):
        ev = g.nodes[eid]
        if ev['status']=='verified' and not (linked(g,eid,'evidences') and ev.get('revision')
                                              and ev.get('result') in ('partial','pass','fail')):
            errors.append(eid+' G2: ofullständig evidens')
    for aid in portfolio(g,'AVV'):
        if g.nodes[aid]['status']=='closed':
            fixes = incoming(g,aid,'resolves')
            if not any(g.nodes[e]['status']=='verified' and g.nodes[e].get('revision')
                       and g.nodes[e].get('result') in ('partial','pass')
                       and linked(g,e,'evidences') & fixes
                       and (linked(g,aid,'blocks') & set(portfolio(g,'TF'))) <= linked(g,e,'evidences')
                       for e in incoming(g,aid,'retests')):
                errors.append(aid+' G2: saknar rättning och länkat omprov')
    return errors


def module_users(g, tid):
    """Expand imports in reverse, never import or execute the application."""
    files = sorted((g.root/'src').rglob('*.js'))
    targets = {p.resolve() for p in files if any(glob_matches(p.relative_to(g.root).as_posix(), x)
               for x in g.nodes[tid].get('write_scope',[]))}
    consumers = defaultdict(set)
    for path in files:
        for name in re.findall(r"""(?:from\s+|import\s*\(?\s*)['"](\.[^'"]+\.js)['"]""",path.read_text()):
            consumers[(path.parent/name).resolve()].add(path.resolve())
    seen = set(targets)
    queue = list(targets)
    while queue:
        for user in consumers[queue.pop()]-seen:
            seen.add(user)
            queue.append(user)
    return sorted(str(p.relative_to(g.root.resolve())) for p in seen-targets)


def cmd_report(g, args):
    print('# Leveransöversikt\n')
    print('Baslinje:',g.config.get('baseline','pending'),'·',len(g.nodes),'objekt\n')
    for lid in sorted(portfolio(g,'LEV'), key=lambda k:g.nodes[k]['order']):
        print('##',lid,g.nodes[lid]['status'],'\n')
        for kind in ('US','T','TF'):
            ids = portfolio(g,kind,lid)
            print('-',kind, sum(is_done(g.nodes[i]) for i in ids),'av',len(ids),'klara')
        print('\n| Epic | Story | Task | Status | Testfall | EV (status/utfall) | Blockerare |')
        print('|---|---|---|---|---|---|---|')
        for tid in portfolio(g,'T',lid):
            us = linked(g,tid,'implements') & set(portfolio(g,'US'))
            epics = {e for u in us for e in linked(g,u,'belongs_to')}
            evs = incoming(g,tid,'evidences')
            for case in linked(g,tid,'test_refs'):
                evs.update(incoming(g,case,'evidences'))
            proof = [f"{e} ({g.nodes[e]['status']}/{g.nodes[e].get('result','–')})" for e in sorted(evs)]
            print('| '+' | '.join(', '.join(sorted(ids)) or '–' for ids in
                  (epics,us,[tid],[g.nodes[tid]['status']],linked(g,tid,'test_refs'),proof,inherited_blockers(g,tid)))+' |')
        print()
    return 0


def cmd_measure(g, args):
    import io, contextlib
    try:
        import tiktoken
        enc = tiktoken.get_encoding(args.encoding)
    except ImportError:
        print('Installera tiktoken för exakta tokenantal. Ingen uppskattning registrerad.')
        return 1
    for profile in ('lean','deep','review'):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            code = cmd_slice(g,argparse.Namespace(id=args.id,profile=profile,base=args.base))
        if code:
            return code
        s = stream.getvalue()
        print(args.id,profile,len(s.encode()),'byte',len(enc.encode_ordinary(s)),args.encoding,'tokens')
    return 0


def cmd_validate(graph: MatrixGraph, _args: argparse.Namespace) -> int:
    errors: list[str] = list(graph.load_errors)
    warnings: list[str] = []

    max_chars = graph.max_summary_chars

    # 1. Node text hygiene + locked status enum (§3.5) + relation target existence + link direction checks
    for nid, node in sorted(graph.nodes.items()):
        ntype = node.get("type")
        status = str(node.get("status", "")).lower()
        if ntype in ALLOWED_STATUSES:
            if not status or status not in ALLOWED_STATUSES[ntype]:
                allowed_str = ", ".join(sorted(ALLOWED_STATUSES[ntype]))
                errors.append(
                    f"{nid} ({ntype}): ogiltig status '{node.get('status')}' (tillåtna enligt §3.5: {allowed_str})."
                )
        summary = node.get("summary")
        if summary is None or not isinstance(summary, str) or not summary.strip():
            errors.append(f"{nid}: saknar giltig 'summary'.")
        else:
            if "```" in summary:
                errors.append(f"{nid}: 'summary' innehåller kodblock (```), vilket är förbjudet i matrisen.")
            if len(summary) > max_chars:
                errors.append(
                    f"{nid}: 'summary' är {len(summary)} tecken (max {max_chars}). Flytta fördjupning till docs/."
                )

        # Check all relation fields on this node
        for rel_name, (allowed_src, allowed_tgt) in RELATION_SCHEMA.items():
            if rel_name not in node:
                continue
            if ntype not in allowed_src:
                errors.append(
                    f"{nid} ({ntype}): ogiltig länkriktning — relationen '{rel_name}' får inte utgå från typ '{ntype}'."
                )
            parsed_items, _ = _parse_relation_items(node[rel_name], nid=nid, rel_name=rel_name)
            for target_id, meta in parsed_items:
                if target_id not in graph.nodes:
                    errors.append(f"{nid}: bruten referens '{rel_name}' -> '{target_id}' (noden saknas).")
                    continue
                ttype = graph.nodes[target_id].get("type")
                if ttype not in allowed_tgt:
                    errors.append(
                        f"{nid} ({ntype}): ogiltig länkriktning '{rel_name}' -> {target_id} ({ttype})."
                    )
                if rel_name == "satisfies" and "mode" in meta:
                    if str(meta["mode"]).upper() not in {"AND", "OR"}:
                        errors.append(f"{nid}: ogiltigt satisfies.mode '{meta['mode']}' (måste vara AND eller OR).")
                if rel_name == "depends_on" and "hardness" in meta:
                    if str(meta["hardness"]).lower() not in {"hard", "soft"}:
                        errors.append(f"{nid}: ogiltigt depends_on.hardness '{meta['hardness']}' (måste vara hard eller soft).")

        # Check read_refs on ready-marked T
        if ntype == "T" and status in READY_TASK_STATUSES:
            for ref in node.get("read_refs") or []:
                ref_path = graph.root / str(ref)
                if not ref_path.exists():
                    errors.append(f"{nid}: read_ref '{ref}' existerar inte på disk.")

    # 2. Cycle detection in depends_on (DFS 3-color)
    color: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done

    def dfs_cycle(u: str, stack: list[str]) -> None:
        color[u] = 1
        stack.append(u)
        for e in graph.out_edges.get(u, []):
            if e.relation != "depends_on" or e.target not in graph.nodes:
                continue
            v = e.target
            if color.get(v, 0) == 1:
                cycle_start = stack.index(v)
                cycle_path = " -> ".join(stack[cycle_start:] + [v])
                errors.append(f"Cykel i depends_on: {cycle_path}")
            elif color.get(v, 0) == 0:
                dfs_cycle(v, stack)
        stack.pop()
        color[u] = 2

    for nid in sorted(graph.nodes):
        if color.get(nid, 0) == 0:
            dfs_cycle(nid, [])

    # 3. Unbroken upward traceability to BEH (exempting rejected nodes and LEV-00/bootstrap/ARK tech tasks)
    def can_reach_beh(start: str) -> bool:
        seen = {start}
        q: deque[str] = deque([start])
        while q:
            cur = q.popleft()
            if graph.nodes[cur].get("type") == "BEH":
                return True
            for e in graph.out_edges.get(cur, []):
                if e.relation in {"derives", "satisfies", "implements"} and e.target in graph.nodes and e.target not in seen:
                    seen.add(e.target)
                    q.append(e.target)
        return False

    def is_exempt_tech_task(nid: str) -> bool:
        node = graph.nodes[nid]
        if node.get("type") != "T":
            return False
        deliv = node.get("delivery")
        if deliv and is_bootstrap_delivery(graph.nodes.get(deliv)):
            return True
        if deliv == "LEV-00":
            return True
        for e in graph.out_edges.get(nid, []):
            if e.relation in {"implements", "depends_on"} and graph.nodes.get(e.target, {}).get("type") == "ARK":
                return True
        return False

    for nid, node in sorted(graph.nodes.items()):
        if is_rejected(node):
            continue
        ntype = node.get("type")
        if ntype in {"FK", "IFK", "US", "TK", "T"}:
            if ntype == "T" and is_exempt_tech_task(nid):
                continue
            if not can_reach_beh(nid):
                errors.append(f"{nid} ({ntype}): saknar obruten spårbarhet uppåt till BEH.")

    # 4. Active non-bootstrap delivery checks: OR branches, UI design-BES, and scoped TF coverage (§4.4)
    act_levs = {
        lid for lid in active_deliveries(graph)
        if not is_bootstrap_delivery(graph.nodes.get(lid))
    }
    if act_levs:
        active_us = {
            nid for nid, n in graph.nodes.items()
            if n.get("type") == "US" and n.get("delivery") in act_levs and not is_rejected(n)
        }
        active_reqs: set[str] = set(active_us)
        for uid in active_us:
            active_reqs.update(a for a in _collect_ancestors(graph, uid) if not is_rejected(graph.nodes.get(a)))

        # Active scope also includes non-rejected TKs/ARKs/TFs/Ts belonging to or satisfying active_reqs
        active_scope: set[str] = set(active_reqs)
        for nid, n in graph.nodes.items():
            if is_rejected(n):
                continue
            if n.get("delivery") in act_levs:
                active_scope.add(nid)
            if n.get("type") in {"TK", "ARK"}:
                if any(e.relation == "satisfies" and e.target in active_reqs for e in graph.out_edges.get(nid, [])):
                    active_scope.add(nid)

        # OR branches: at most one non-rejected winner, decided by an approved BES pointing to the winning node
        or_groups: dict[str, list[str]] = defaultdict(list)  # target_req -> [non-rejected source TK/ARK]
        for nid, edges in graph.out_edges.items():
            if is_rejected(graph.nodes.get(nid)):
                continue
            for e in edges:
                if e.relation == "satisfies" and str(e.meta.get("mode", "AND")).upper() == "OR":
                    if e.target in active_reqs or graph.nodes.get(nid, {}).get("delivery") in act_levs:
                        or_groups[e.target].append(nid)

        for target_req, sources in sorted(or_groups.items()):
            unique_sources = sorted(set(sources))
            if len(unique_sources) > 1:
                errors.append(
                    f"Flera aktiva OR-grenar i aktiv leverans för '{target_req}' ({', '.join(unique_sources)}): "
                    "peka ut vinnande nod via godkänt BES och sätt förlorande alternativ till status: rejected."
                )
            else:
                winner = unique_sources[0]
                has_bes = any(
                    e.relation == "decides"
                    and graph.nodes.get(e.source, {}).get("type") == "BES"
                    and is_done(graph.nodes[e.source])
                    for e in graph.in_edges.get(winner, [])
                )
                if not has_bes:
                    errors.append(
                        f"Oavgjord OR-gren i aktiv leverans för '{target_req}' ({winner}): saknar godkänt BES som pekar på vinnande nod."
                    )

        # Global approved design/ui ARK (if any) that UI stories can inherit design-BES from
        global_design_arks = {
            aid for aid, anode in graph.nodes.items()
            if anode.get("type") == "ARK"
            and is_done(anode)
            and str(anode.get("category", "")).lower() in {"design", "ui"}
        }

        def _has_approved_design_bes(target_id: str) -> bool:
            return any(
                e.relation == "decides"
                and graph.nodes.get(e.source, {}).get("type") == "BES"
                and is_done(graph.nodes[e.source])
                and str(graph.nodes[e.source].get("category", "")).lower() in {"design", "ui"}
                for e in graph.in_edges.get(target_id, [])
            )

        has_global_ui_design_bes = any(_has_approved_design_bes(aid) for aid in global_design_arks)

        # UI-touching US in active deliveries must have an approved design/ui BES (direct, via EP, or global UI-ARK)
        for uid in sorted(active_us):
            unode = graph.nodes[uid]
            if unode.get("ui") is True:
                parent_eps = [
                    e.target for e in graph.out_edges.get(uid, [])
                    if e.relation == "belongs_to" and e.target in graph.nodes
                ]
                has_design_bes = (
                    _has_approved_design_bes(uid)
                    or any(_has_approved_design_bes(eid) for eid in parent_eps)
                    or has_global_ui_design_bes
                )
                if not has_design_bes:
                    errors.append(
                        f"{uid}: UI-berörd US i aktiv leverans ({unode.get('delivery')}) saknar kopplat godkänt design-BES."
                    )

        # Applicable requirements (US, FK, IFK) in active deliveries must have at least one non-rejected TF
        for rid in sorted(active_reqs):
            rnode = graph.nodes.get(rid)
            if not rnode or is_rejected(rnode) or rnode.get("type") not in {"US", "FK", "IFK"}:
                continue
            has_tf = any(
                e.relation in {"verifies", "validates"}
                and graph.nodes.get(e.source, {}).get("type") == "TF"
                and not is_rejected(graph.nodes[e.source])
                for e in graph.in_edges.get(rid, [])
            )
            if not has_tf:
                errors.append(
                    f"{rid} ({rnode.get('type')}): saknar kopplat testfall (TF) i aktiv leverans."
                )

        # High/critical risks relevant to active non-bootstrap deliveries must have at least one TF
        relevant_risks: set[str] = set()
        for rsk_id, rsk in graph.nodes.items():
            if rsk.get("type") != "RISK":
                continue
            if str(rsk.get("severity", "")).lower() not in {"high", "critical"}:
                continue
            affects_active = any(
                e.relation == "affects" and e.target in active_scope
                for e in graph.out_edges.get(rsk_id, [])
            )
            mitigated_by_active = any(
                e.relation in {"mitigates", "verifies"} and e.source in active_scope
                for e in graph.in_edges.get(rsk_id, [])
            )
            if affects_active or mitigated_by_active:
                relevant_risks.add(rsk_id)

        for rsk_id in sorted(relevant_risks):
            rsk = graph.nodes[rsk_id]
            has_tf = any(
                e.relation in {"verifies", "mitigates"}
                and graph.nodes.get(e.source, {}).get("type") == "TF"
                and not is_rejected(graph.nodes[e.source])
                for e in graph.in_edges.get(rsk_id, [])
            )
            if not has_tf:
                errors.append(
                    f"{rsk_id} (RISK, {rsk.get('severity')}): saknar kopplat testfall (TF) via verifies/mitigates."
                )

    if not errors:
        errors.extend(gates(graph))
    if warnings:
        print("VARNINGAR:")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print(f"VALIDERING MISSLYCKADES ({len(errors)} fel):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"OK: Matrisen är giltig ({len(graph.nodes)} noder, 0 fel).")
    return 0


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="work.py",
        description="Pythonmotor för AI-driven krav- och leveransstyrning (metod v0.6.4).",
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

    p_slice = sub.add_parser("slice", help="Kirurgiskt tvåblocks-kontextutsnitt för en nod.")
    p_slice.add_argument("id", help="Nod-ID (t.ex. T-014, US-010, FK-001).")
    p_slice.add_argument("--profile", required=True, choices=["lean", "deep", "review"], help="Kontextprofil.")
    p_slice.add_argument("--base", default="origin/main", help="Git-bas för diff i --profile review.")

    p_imp = sub.add_parser("impact", help="Konsekvensanalys nedströms från angivet ID.")
    p_imp.add_argument("id", help="Startnodens ID.")

    p_scope = sub.add_parser("check-scope", help="Kontrollera git diff mot Taskens write_scope och spikes/-förbud.")
    p_scope.add_argument("task_id", help="Task-ID (t.ex. T-014).")
    p_scope.add_argument("--base", default="origin/main", help="Git-bas för diff (standard: origin/main).")

    sub.add_parser("validate", help="Validera YAML-syntax, grafhygien, spårbarhet och budgetar.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = args.root.resolve() if args.root else Path(__file__).resolve().parent.parent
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


if __name__ == "__main__":
    sys.exit(main())
