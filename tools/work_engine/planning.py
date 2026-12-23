"""Runnable tasks and delivery ordering."""
from __future__ import annotations

from collections import defaultdict
import argparse
from .dependencies import active_deliveries, active_task_branches, compute_task_tier, inherited_blockers
from .graph import MatrixGraph, is_done, is_rejected
from .schema import READY_TASK_STATUSES
from .validation import cmd_validate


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
    in_flight_ids = []
    blocked_ids = []
    for nid in sorted(selected):
        node = graph.nodes[nid]
        if is_done(node):
            continue
        unresolved_hard = [d for d in sorted(hard_deps[nid]) if not is_done(graph.nodes[d])] + sorted(set(ext_blockers[nid]))
        if unresolved_hard:
            blocked_ids.append((nid, unresolved_hard))
        elif node.get("type") == "T":
            t_status = str(node.get("status", "draft")).lower()
            if t_status in READY_TASK_STATUSES:
                runnable_ids.append(nid)
            elif t_status in {"in_progress", "implemented", "in_review"}:
                in_flight_ids.append(f"{nid} [{t_status}]")
            else:
                blocked_ids.append((nid, [f"status {t_status} (ej ready)"]))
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
    if in_flight_ids:
        lines.append(f"- **Pågående / i granskning ({len(in_flight_ids)}):** {', '.join(in_flight_ids)}")
    lines.append(f"- **Blockerade spår ({len(blocked_ids)}):**")
    for nid, reasons in blocked_ids:
        lines.append(f"  - `{nid}` väntar på: {', '.join(reasons)}")

    print("\n".join(lines))
    return 0 if not remaining else 1


def completion_hints(graph: MatrixGraph) -> list[str]:
    """Resume at a real next gate even after the coding queue is exhausted."""
    hints = []
    for lid, lev in sorted(graph.nodes.items()):
        if lev.get('type') != 'LEV' or lev.get('status') not in ('active','in_review','awaiting_acceptance','blocked'):
            continue
        pending = {kind: sorted(k for k,n in graph.nodes.items() if n.get('type')==kind
                               and n.get('delivery')==lid and not is_done(n) and not is_rejected(n))
                   for kind in ('T','US','TF')}
        def short(ids):
            return ', '.join(ids[:5]) + (f' (+{len(ids)-5})' if len(ids)>5 else '')
        if lev.get('status') == 'blocked' or (lev.get('status') == 'in_review' and pending['T']):
            hints.append(f"{lid}: {len(pending['T'])} Tasks kvar ({short(pending['T']) or 'inga'}). Lös blockerare och förankra återaktivering av byggmandat vid behov.")
            continue
        if pending['T']:
            continue
        if pending['US']:
            hints.append(f"{lid} G3: {len(pending['US'])} Stories kvar: {short(pending['US'])}.")
        if pending['TF']:
            acceptance = [k for k in pending['TF'] if graph.nodes[k].get('level')=='acceptance']
            hints.append(f"{lid} G4: {len(pending['TF'])} prov kvar: {short(pending['TF'])}. "
                         + (f"Acceptansprov: {short(acceptance)}. " if acceptance else '')
                         + "Kontrollera faktiska belägg, även mänskliga/mottagarprov; report vid behov.")
        if not pending['US'] and not pending['TF']:
            hints.append(f"{lid} G4/G5: kontrollera blockerare, samlad evidens och produktägarens ACC/release_ref.")
    return hints


def _unlock_hints(graph: MatrixGraph) -> list[str]:
    """Identify the closest actionable steps to unlock the queue when no Tasks are runnable."""
    act_levs = active_deliveries(graph)
    hints: list[str] = completion_hints(graph)
    if not act_levs:
        draft_levs = sorted(
            nid for nid, n in graph.nodes.items()
            if n.get("type") == "LEV" and str(n.get("status", "")).lower() in {"draft", "ready"}
        )
        if draft_levs:
            hints.append(f"Aktivera en leverans (`status: active`) bland: {', '.join(draft_levs)}.")
        return hints

    # 1. Tasks in active deliveries awaiting G2 review (no open blockers)
    review_ready: list[str] = []
    draft_unblocked: list[str] = []
    active_task_blockers: set[str] = set()
    for nid in sorted(graph.nodes):
        node = graph.nodes[nid]
        if node.get("type") != "T" or is_rejected(node) or node.get("delivery") not in act_levs:
            continue
        status = str(node.get("status", "")).lower()
        blks = inherited_blockers(graph, nid)
        active_task_blockers.update(blks)
        hard_unfinished = [
            e.target for e in graph.out_edges.get(nid, [])
            if e.relation == "depends_on"
            and str(e.meta.get("hardness", "hard")).lower() == "hard"
            and (not graph.nodes.get(e.target) or (not is_done(graph.nodes[e.target]) and not is_rejected(graph.nodes[e.target])))
        ]
        if status in {"in_review", "implemented"} and not blks and not hard_unfinished:
            review_ready.append(f"{nid} [{status}]")
        elif status == "draft" and not blks and not hard_unfinished:
            draft_unblocked.append(nid)

    if review_ready:
        hints.append(f"Slutför G2-granskning och registrera EV för: {', '.join(review_ready)}.")

    # 2. Open AVVs blocking active delivery tasks without an open/ready/in-progress resolving Task
    avvs_needing_task: list[str] = []
    for avv_id in sorted(active_task_blockers):
        avv = graph.nodes.get(avv_id)
        if not avv or avv.get("type") != "AVV" or str(avv.get("status", "")).lower() != "open":
            continue
        has_fix = any(
            e.relation == "resolves"
            and graph.nodes.get(e.source, {}).get("type") == "T"
            and not is_rejected(graph.nodes.get(e.source))
            and not is_done(graph.nodes.get(e.source))
            for e in graph.in_edges.get(avv_id, [])
        )
        if not has_fix:
            avvs_needing_task.append(f"{avv_id} ({avv.get('title', '')})")
    if avvs_needing_task:
        hints.append(f"Skapa en `ready` rättnings-Task (`resolves`) för: {', '.join(avvs_needing_task)}.")

    # 3. Unblocked draft Tasks in active deliveries only waiting for status: ready
    if draft_unblocked:
        hints.append(f"Markera `status: ready` för oblockerade utkast: {', '.join(draft_unblocked)}.")

    return hints


def cmd_next(graph: MatrixGraph, _args: argparse.Namespace) -> int:
    nxt = runnable_tasks(graph)
    lines = ["# Nästa körbara Tasks", ""]
    if not nxt:
        lines.append("Inga körbara Tasks tillgängliga (antingen saknas Tasks eller så är alla blockerade/klara).")
        hints = _unlock_hints(graph)
        if hints:
            lines.append("")
            lines.append("## Närmast att låsa upp")
            for h in hints:
                lines.append(f"- {h}")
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
