"""Blockers, Git task claims and task complexity."""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
from .graph import MatrixGraph, is_done, is_rejected, linked, _collect_ancestors
from .schema import ACTIVE_DELIVERY_STATUSES, OPEN_AVV_STATUSES


SENSITIVE_SCOPE_KEYWORDS = ("auth", "payment", "pay", "db", "schema", "migration", "contract", "security", "crypto")


def task_branch_ids(ref: str) -> list[str]:
    """One coherent PR may explicitly claim several Tasks, in dependency order."""
    match = re.fullmatch(r"(?:origin/)?task/(T-\d+(?:\+T-\d+)*)(?:-[^+]+)?", ref)
    if not match:
        return []
    ids = match.group(1).split("+")
    return ids if len(ids) == len(set(ids)) else []


def task_group_errors(graph: MatrixGraph, ids: list[str]) -> list[str]:
    """Check build mandate and hard dependencies; earlier members can satisfy later ones."""
    if not ids or len(ids) != len(set(ids)):
        return ["Ogiltig eller duplicerad Task-lista"]
    errors = []
    known = [graph.nodes.get(tid, {}) for tid in ids]
    deliveries = {node.get("delivery") for node in known}
    if len(deliveries) != 1 or None in deliveries:
        errors.append("Tasks måste tillhöra samma leverans")
    earlier = set()
    for tid, node in zip(ids, known):
        if node.get("type") != "T":
            errors.append(f"{tid}: okänd Task")
            continue
        if node.get("delivery") not in active_deliveries(graph):
            errors.append(f"{tid}: saknar aktivt byggmandat")
        if node.get("status") not in {"ready", "in_progress", "implemented", "in_review"}:
            errors.append(f"{tid}: ej körbar status {node.get('status')}")
        if not node.get("verify_cmd") or not node.get("write_scope"):
            errors.append(f"{tid}: saknar verifieringskommando eller scope")
        unresolved = set(inherited_blockers(graph, tid)) - earlier
        if unresolved:
            errors.append(f"{tid}: blockerad av {', '.join(sorted(unresolved))}")
        earlier.add(tid)
    return errors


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
            claimed.update(task_branch_ids(ref))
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
            # Unresolved changes to the task's requirement chain need a new decision.
            targets = {nid, *_collect_ancestors(graph,nid), *linked(graph,nid,'test_refs')}
            targets.update(k for k,n in graph.nodes.items() if n.get('type')=='IFK' and n.get('scope')=='global')
            targets.update(e.source for k in tuple(targets) for e in graph.in_edges.get(k, []) if e.relation=='decides')
            blockers.update(e.source for k in targets for e in graph.in_edges.get(k, [])
                            if e.relation=='amends' and graph.nodes.get(e.source,{}).get('status')=='open')
            blockers.difference_update(linked(graph,nid,'resolves'))
    blockers.discard(nid)
    return sorted(blockers)


def compute_task_tier(graph: MatrixGraph, tid: str) -> tuple[str, list[str]]:
    """Deterministically compute tier ('low' | 'strong') and reasons per v0.6.5 §4.3."""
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
