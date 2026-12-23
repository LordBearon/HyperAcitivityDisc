"""Agent contract and task-specific context."""
from __future__ import annotations

from typing import Any
import argparse
import sys
from .dependencies import inherited_blockers
from .graph import MatrixGraph, _collect_ancestors, is_rejected, linked, incoming
from .scope import module_users, review_files


CONTRACT_START = "<!-- AGENT-CONTRACT:START -->"


CONTRACT_END = "<!-- AGENT-CONTRACT:END -->"


def extract_architecture_checklist(graph: MatrixGraph) -> str:
    """Read the canonical architecture section; fail closed if it is missing."""
    text = graph.method_doc_path().read_text(encoding="utf-8")
    start = "<!-- ARCH-CHECKLIST:START -->"
    end = "<!-- ARCH-CHECKLIST:END -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError("Metodspecifikationen saknar entydig arkitekturchecklista.")
    section = text.split(start, 1)[1].split(end, 1)[0].strip()
    if not section or text.index(end) <= text.index(start):
        raise ValueError("Metodspecifikationen har ogiltig arkitekturchecklista.")
    return section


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


def cmd_contract(graph: MatrixGraph, _args: argparse.Namespace) -> int:
    try:
        print(extract_contract(graph))
        return 0
    except (FileNotFoundError, ValueError) as exc:
        print(f"FEL: {exc}", file=sys.stderr)
        return 1


def cmd_context(graph: MatrixGraph, args: argparse.Namespace) -> int:
    if args.phase != "arch":
        print(f"FEL: Okänd fas '{args.phase}'. Stödda faser: arch", file=sys.stderr)
        return 1

    try:
        checklist = extract_architecture_checklist(graph)
    except (OSError, ValueError) as exc:
        print(f"FEL: {exc}", file=sys.stderr)
        return 1

    domain = args.domain
    lines = [
        f"# Arkitektur- och driftunderlag · {graph.config.get('project_name', 'Projekt')}"
        + (f" (domän: {domain})" if domain else " (alla domäner)"),
        "",
        checklist,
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


def _select_slice_nodes(
    graph: MatrixGraph, nid: str, profile: str
) -> tuple[list[str], set[str], list[str], list[str], list[str], list[str]]:
    """Select the traceable scope independently of text formatting."""
    node = graph.nodes[nid]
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

    return effective_targets, indirect_tks, direct_tfs, direct_bes, inh_blockers, related_risks


def cmd_slice(graph: MatrixGraph, args: argparse.Namespace) -> int:
    ids = args.id.split("+")
    if any(nid not in graph.nodes for nid in ids):
        print(f"FEL: Okänt ID i '{args.id}'.", file=sys.stderr)
        return 1
    nodes = [graph.nodes[nid] for nid in ids]
    if len(ids) > 1 and (len(set(ids)) != len(ids)
            or any(n["type"] != "T" for n in nodes)
            or len({n.get("delivery") for n in nodes}) != 1):
        print("FEL: grupputdrag kräver unika Tasks i samma leverans.", file=sys.stderr)
        return 1
    profile = args.profile
    try:
        block1 = _build_block1(graph)
    except (FileNotFoundError, ValueError) as exc:
        print(f"FEL: {exc}", file=sys.stderr)
        return 1

    b2 = [f"# BLOCK 2 · UPPGIFTSSPECIFIKT UTSNITT ({args.id} · profil: {profile})", ""]
    for node in nodes:
        nid = node["id"]
        b2.extend([f"## Fokusnod: {nid} · {node.get('title', '')}",
                   f"- **Typ:** `{node['type']}` | **Status:** `{node['status']}`"
                   + (f" | **Leverans:** `{node['delivery']}`" if node.get("delivery") else ""),
                   f"- **Sammanfattning:** {node.get('summary', '')}"])
        for ac in node.get("ac", []):
            b2.append(f"  - AC: {ac}")
        for key in ("write_scope", "read_refs", "refs"):
            if node.get(key):
                b2.append(f"- **{key}:** " + ", ".join(f"`{p}`" for p in node[key]))
        if node.get("verify_cmd") and len(ids)==1:
            b2.append(f"- **verify_cmd:** `{node['verify_cmd']}`")
        if node["type"] == "T":
            for key in (("implements","test_refs","resolves") if len(ids)>1 else ("resolves",)):
                if linked(graph,nid,key):
                    b2.append(f"- {key}: " + ", ".join(sorted(linked(graph,nid,key))))
            blockers = inherited_blockers(graph,nid)
            if blockers:
                b2.append("P0 · blockerare: " + ", ".join(blockers))
        b2.append("")

    if len(ids)>1:
        commands = {}
        for node in nodes:
            if node.get("verify_cmd"):
                commands.setdefault(node["verify_cmd"],[]).append(node["id"])
        b2.append("## Samlad verifiering")
        for command,members in commands.items():
            b2.append(f"- {', '.join(members)}: `{command}`")
        b2.append("")
    selected = [_select_slice_nodes(graph,nid,profile) for nid in ids]
    targets, indirect_tks, tfs, decisions, blockers, risks = [
        set().union(*values) for values in zip(*selected)]
    direct = {e.target for nid in ids for e in graph.out_edges.get(nid,[])
              if not is_rejected(graph.nodes.get(e.target))}
    task_group = all(n["type"] == "T" for n in nodes)
    refs = {t for nid in ids for t in linked(graph,nid,"test_refs")}
    shown = refs & tfs if task_group and profile != "deep" else tfs
    if profile != "deep" and len(nodes)==1 and nodes[0]["type"]=="US":
        representative = nodes[0].get("representative_tf")
        if representative in tfs:
            shown = {representative}
    deferred = tfs - shown
    if task_group:
        consumers = sorted({f for nid in ids for f in module_users(graph,nid)})
        if consumers:
            b2.append("Delade moduler · kontrollera även " + ", ".join(consumers))
    if deferred:
        b2.append("Övriga relaterade TF (Story/leverans eller när ändringen påverkar dem): "
                  + ", ".join(sorted(deferred)))
    # An AVV resolved by the Task is excluded from inherited blockers on purpose.
    # It must still be visible along with explicit cross-delivery impact.
    avvs = {a for nid in ids for a in linked(graph,nid,"resolves")}
    avvs.update(a for nid in {*ids,*shown} for a in incoming(graph,nid,"affects")
                if graph.nodes[a]["type"]=="AVV")
    avvs.update(a for a in blockers if graph.nodes.get(a,{}).get("type")=="AVV")
    if avvs:
        b2.append("\n## Avvikelser (rättelse och påverkan, inte nytt Task-scope)")
        for aid in sorted(avvs):
            b2.append(_format_node_brief(graph.nodes[aid]))
            for affected in sorted(linked(graph,aid,"blocks") | linked(graph,aid,"affects")):
                n=graph.nodes[affected]
                b2.append(f"  - {affected} [{n['status']}, {n.get('delivery','–')}] {n['title']}")
        b2.append("")

    explicit = direct | {x for tf in shown for x in linked(graph,tf,"verifies")}
    full_reqs = direct | {x for tf in shown for x in linked(graph,tf,"verifies")
                          if graph.nodes[x]["type"] in {"FK","IFK","TK"}}
    us = {t for t in {*ids,*direct} if graph.nodes[t]["type"]=="US"}
    # A decision on a derived requirement or the owning Epic binds the Story.
    binds = full_reqs | {x for uid in us for x in linked(graph,uid,"derives") | linked(graph,uid,"belongs_to")}
    full_reqs.update(t for t in indirect_tks if linked(graph,t,"satisfies") & us)
    binds.update(full_reqs)
    direct_decisions = {a for target in {*ids,*binds} for a in incoming(graph,target,"decides")
                        if not is_rejected(graph.nodes[a])}
    decisions.update(direct_decisions)
    direct_risks = {a for target in {*ids,*binds} for a in incoming(graph,target,"affects")
                    if graph.nodes[a]["type"]=="RISK"}
    direct_risks.update(r for target in {*ids,*binds,*shown}
                        for r in linked(graph,target,"mitigates") if graph.nodes[r]["type"]=="RISK")
    risks.update(direct_risks)
    ancestors = {a for nid in ids for a in _collect_ancestors(graph,nid)
                 if not is_rejected(graph.nodes[a])}
    prefix_ids = {k for k,n in graph.nodes.items() if
                  (n["type"]=="IFK" and n.get("scope")=="global") or
                  (n["type"]=="ARK" and n.get("status") in {"approved","locked"})}
    if profile == "deep":
        b2.append("## Full spårbarhetsgren uppåt (inkl. kopplade TK)")
        reqs = ancestors | indirect_tks
        nearby = set(blockers) | risks | decisions
        frontier = {*ids,*ancestors,*tfs}
        for _ in range(2):
            nxt = {e.target for cur in frontier for e in graph.out_edges.get(cur,[])
                   if e.relation in {"depends_on","mitigates"} and not is_rejected(graph.nodes.get(e.target))}
            nxt.update(e.source for cur in frontier for e in graph.in_edges.get(cur,[])
                       if e.relation in {"decides","blocks","amends","affects"} and not is_rejected(graph.nodes.get(e.source)))
            nearby.update(nxt)
            frontier = nxt
        blockers.update(x for x in nearby if graph.nodes[x]["type"] in {"DEP","AVV","CR"})
        risks.update(x for x in nearby if graph.nodes[x]["type"]=="RISK")
        decisions.update(x for x in nearby if graph.nodes[x]["type"]=="BES")
    else:
        b2.append("## Direkt kopplade krav och TK" if profile == "lean"
                  else "## Kravunderlag för oberoende granskning (utan utförarresonemang)")
        reqs = targets | {k for k in explicit | binds if graph.nodes[k]["type"] in {"FK","IFK","TK"}}
        if profile == "review":
            reqs.update(k for target in binds for k in linked(graph,target,"derives") if graph.nodes[k]["type"]=="BEH")
    for rid in sorted(reqs - set(ids)):
        n = graph.nodes[rid]
        if n["type"] not in {"BEH","FK","IFK","US","TK","ARK","EP"}:
            continue
        if rid in prefix_ids:
            b2.append(f"- **{rid}** (se Block 1)")
        elif profile == "deep" or rid in full_reqs or rid in us:
            b2.append(_format_node_brief(n))
        else:
            b2.append(f"- **{rid}** {n.get('title','')}")
        if n["type"] == "US":
            for ac in n.get("ac",[]):
                b2.append(f"  - AC: {ac}")
    if blockers or risks:
        b2.append("\n## Ärvda blockerare och risker (DEP / AVV / RISK)")
        for rid in sorted((blockers | risks) - avvs):
            if rid not in graph.nodes:
                continue
            n=graph.nodes[rid]
            if profile=="deep" or rid in blockers or rid in direct_risks:
                b2.append(_format_node_brief(n))
            else:
                b2.append(f"- **{rid}** {n.get('title','')}")
    if decisions:
        b2.append("\n## Berörda beslut (BES)")
        for rid in sorted(decisions):
            n=graph.nodes[rid]
            b2.append(_format_node_brief(n) if profile=="deep" or rid in direct_decisions
                      else f"- **{rid}** {n.get('title','')}")
    if shown:
        b2.append("\n## Testreferenser (TF; körning enligt verify_cmd)")
        # A system/quality case can be machine-verifiable and its concrete
        # fixture or expected result may add to the Story AC. Keep explicitly
        # linked TF criteria, not inferred prose or a level-based omission.
        b2.extend(_format_node_brief(graph.nodes[t]) for t in sorted(shown))
    if profile=="review":
        b2.extend(["\n## Ändrade filer", review_files(graph.root,args.base)])
    b2.append("")

    block2 = "\n".join(b2)
    output = block1 + "\n\n---\n\n" + block2
    block1_tokens = estimate_tokens(block1)
    block2_tokens = estimate_tokens(block2)
    tokens = estimate_tokens(output)

    footer = [f"\n---\n**Tokenuppskattning:** ~{tokens} tokens (Block 1: ~{block1_tokens}, Block 2: ~{block2_tokens})"]
    budget = graph.token_budgets.get(f"{profile}_slice_max", 2500 if profile == "lean" else None)
    if budget is not None and block2_tokens > budget:
        footer.append(
            f"**VARNING:** `--profile {profile}`-utsnittet (Block 2: ~{block2_tokens} tokens) överskrider budgeten ({budget} tokens). "
            "Avgränsa läsningen till berörda krav och filer."
        )

    print(output + "\n".join(footer))
    return 0


def cmd_measure(g, args):
    import io, contextlib
    enc = None
    try:
        import tiktoken
        enc = tiktoken.get_encoding(args.encoding)
    except ImportError:
        print('OBS: tiktoken saknas — visar exakta byte/rader och uppskattade tokens (installera tiktoken för exakta tokenantal).')
    for profile in ('lean', 'deep', 'review'):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            code = cmd_slice(g, argparse.Namespace(id=args.id, profile=profile, base=args.base))
        if code:
            return code
        s = stream.getvalue()
        n_bytes = len(s.encode())
        n_lines = len(s.splitlines())
        if enc is not None:
            print(args.id, profile, n_bytes, 'byte', len(enc.encode_ordinary(s)), args.encoding, 'tokens')
        else:
            print(f"{args.id} {profile} {n_bytes} byte ({n_lines} rader), ~{estimate_tokens(s)} tokens (uppskattning)")
        # The lean limit applies to the task-specific block, not the full
        # prefix plus footer.
        prefix, separator, task_and_footer = s.partition("\n\n---\n\n# BLOCK 2")
        if separator:
            task, _, _ = ("# BLOCK 2" + task_and_footer).rpartition("\n---\n**Tokenuppskattning:**")
            if enc is not None:
                b1, b2 = (len(enc.encode_ordinary(part)) for part in (prefix, task))
                print(f"  Block 1: {b1}; Block 2: {b2} tokens (exakt, exkl. fotnot).")
            else:
                b1, b2 = (estimate_tokens(part) for part in (prefix, task))
                print(f"  Block 1: ~{b1} ({len(prefix.encode())} byte); Block 2: ~{b2} ({len(task.encode())} byte) tokens (uppskattning, exkl. fotnot).")
            budget = g.token_budgets.get(f"{profile}_slice_max")
            if budget is not None and b2 > budget:
                print(f"  Över konfigurerad Block 2-budget: {b2} > {budget}.")
    return 0
