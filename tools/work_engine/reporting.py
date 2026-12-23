"""Status, report and impact read views."""
from __future__ import annotations

from collections import defaultdict, deque
import argparse
import sys
from .dependencies import inherited_blockers
from .graph import MatrixGraph, incoming, is_done, is_rejected, linked, portfolio
from .planning import runnable_tasks, _unlock_hints
from .schema import OPEN_AVV_STATUSES
from .scope import module_users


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
        lines.append(f"- **{eid}** {ep.get('title', '')} — US: {done_us}/{len(us_in_ep)}")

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
        lines.extend(f"- {hint}" for hint in _unlock_hints(graph))
    else:
        for tid, tier, reasons in nxt[:5]:
            t = graph.nodes[tid]
            rtxt = f" ({', '.join(reasons)})" if reasons else ""
            lines.append(f"- **{tid}** [{tier}] {t.get('title', '')}{rtxt}")

    print("\n".join(lines))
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

    avv_impact = linked(graph,start_id,"affects") if snode["type"]=="AVV" else {
        a for a in incoming(graph,start_id,"affects") if graph.nodes[a]["type"]=="AVV"}
    if avv_impact:
        lines.extend(["## AVV-påverkan (ej Task-scope)", "- "+", ".join(sorted(avv_impact)), ""])
    if potential_us:
        lines.extend([
            "",
            "## Potentiellt påverkade Stories (kräver bedömning)",
            "- **US (" + str(len(potential_us)) + "):** " + ", ".join(f"`{uid}`" for uid in sorted(potential_us)),
        ])

    print("\n".join(lines))
    return 0


def cmd_report(g, args):
    def format_evs(evs):
        return [f"{e} ({g.nodes[e]['status']}/{g.nodes[e].get('result','–')})" for e in sorted(evs)]

    print('# Leveransöversikt\n')
    print('Baslinje:',g.config.get('baseline','pending'),'·',len(g.nodes),'objekt\n')
    for lid in sorted(portfolio(g,'LEV'), key=lambda k:g.nodes[k]['order']):
        print('##',lid,g.nodes[lid]['status'],'\n')
        for kind in ('US','T','TF'):
            ids = portfolio(g,kind,lid)
            print('-',kind, sum(is_done(g.nodes[i]) for i in ids),'av',len(ids),'klara')
        for aid in portfolio(g,'AVV'):
            affected = [t for t in linked(g,aid,'affects') if g.nodes[t].get('delivery')==lid]
            if affected:
                print('-',aid,g.nodes[aid]['status'],'· berör (ej Task-scope):',', '.join(sorted(affected)))
        pending = [g.nodes[t] for t in portfolio(g,'TF',lid) if not is_done(g.nodes[t])]
        for levels, label in [(('acceptance','VAL'),'Acceptans/VAL'),(('system','quality','integration'),'Övriga system-/kvalitets-/integrationsprov')]:
            cases = [t['id'] for t in pending if t.get('level') in levels]
            if cases:
                print('- '+label+' (kontrollera mottagare/läsare):',', '.join(cases))
        print('\n| Epic | Story | Task | Status | Testfall | Direkt EV (status/utfall) | Övriga EV via TF (status/utfall) | Blockerare |')
        print('|---|---|---|---|---|---|---|---|')
        for tid in portfolio(g,'T',lid):
            us = {u for u in linked(g,tid,'implements') if g.nodes.get(u,{}).get('type')=='US' and not is_rejected(g.nodes.get(u))}
            epics = {e for u in us for e in linked(g,u,'belongs_to')}
            direct_evs = incoming(g,tid,'evidences')
            related_evs = {e for case in linked(g,tid,'test_refs') for e in incoming(g,case,'evidences')} - direct_evs
            print('| '+' | '.join(', '.join(sorted(ids)) or '–' for ids in
                  (epics,us,[tid],[g.nodes[tid]['status']],linked(g,tid,'test_refs'),format_evs(direct_evs),format_evs(related_evs),inherited_blockers(g,tid)))+' |')
        print()
    return 0
