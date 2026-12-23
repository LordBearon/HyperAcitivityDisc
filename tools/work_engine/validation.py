"""Structural and traceability validation."""
from __future__ import annotations

from collections import defaultdict, deque
import argparse
from .dependencies import active_deliveries
from .gates import gates
from .graph import (
    MatrixGraph,
    _collect_ancestors,
    _parse_relation_items,
    is_bootstrap_delivery,
    is_done,
    is_rejected,
)
from .schema import ALLOWED_STATUSES, READY_TASK_STATUSES, RELATION_SCHEMA


def _validate_structure(graph: MatrixGraph, errors: list[str]) -> None:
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
            if ntype != "EV" and summary.split()[-1] == "PR":
                errors.append(f"{nid}: avklippt summary. Citera hela värdet med PR-nummer.")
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
                if (ttype not in allowed_tgt or (rel_name == "affects" and
                        ((ntype == "AVV" and ttype not in {"TF","US"}) or
                         (ntype == "RISK" and ttype == "TF")))):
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


def _validate_cycles(graph: MatrixGraph, errors: list[str]) -> None:
    # 2. Cycle detection in depends_on (DFS 3-color)
    color: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done

    # Explicit stack preserves DFS order without Python's recursion limit.
    for nid in sorted(graph.nodes):
        if color.get(nid, 0) != 0:
            continue
        path = [nid]
        positions = {nid: 0}
        color[nid] = 1
        stack = [(nid, iter(graph.out_edges.get(nid, [])))]
        while stack:
            u, edges = stack[-1]
            e = next(edges, None)
            if e is None:
                stack.pop()
                path.pop()
                positions.pop(u)
                color[u] = 2
                continue
            if e.relation != "depends_on" or e.target not in graph.nodes:
                continue
            v = e.target
            if color.get(v, 0) == 1:
                cycle_path = " -> ".join(path[positions[v]:] + [v])
                errors.append(f"Cykel i depends_on: {cycle_path}")
            elif color.get(v, 0) == 0:
                color[v] = 1
                positions[v] = len(path)
                path.append(v)
                stack.append((v, iter(graph.out_edges.get(v, []))))


def _validate_traceability(graph: MatrixGraph, errors: list[str]) -> None:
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


def _validate_active_scope(graph: MatrixGraph, errors: list[str]) -> None:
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


def cmd_validate(graph: MatrixGraph, _args: argparse.Namespace) -> int:
    errors: list[str] = list(graph.load_errors)
    warnings: list[str] = []

    _validate_structure(graph, errors)
    _validate_cycles(graph, errors)
    _validate_traceability(graph, errors)
    _validate_active_scope(graph, errors)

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
