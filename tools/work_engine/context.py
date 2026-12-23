"""Agent contract and task-specific context."""
from __future__ import annotations

from typing import Any
import argparse
import sys
from .dependencies import inherited_blockers
from .graph import MatrixGraph, _collect_ancestors, is_rejected, linked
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

    effective_targets, indirect_tks, direct_tfs, direct_bes, inh_blockers, related_risks = _select_slice_nodes(graph, nid, profile)
    if node.get("type") == "T":
        consumers = module_users(graph,nid)
        if consumers:
            b2.append("Delade moduler · kontrollera även " + ", ".join(consumers))
        if inh_blockers:
            b2.append("P0 · blockerare: " + ", ".join(inh_blockers))

    # All linked cases remain available for risk/TK discovery above and
    # for deep/Story context. A Task's lean/review packet should not imply
    # that every case validating the Story has to run now.
    shown_tfs = direct_tfs
    deferred_tfs = []
    if node.get("type") == "T" and profile in {"lean", "review"}:
        own_refs = linked(graph, nid, "test_refs")
        shown_tfs = [t for t in direct_tfs if t in own_refs]
        deferred_tfs = [t for t in direct_tfs if t not in own_refs]
        if deferred_tfs:
            b2.append("Övriga relaterade TF (Story/leverans eller när ändringen påverkar dem): "
                      + ", ".join(deferred_tfs) + ". För detaljer använd deep.")
            b2.append("")

    if profile == "lean":
        reqs = [graph.nodes[t] for t in effective_targets if graph.nodes[t].get("type") in {"FK", "IFK", "US", "TK", "ARK"}]
        if reqs:
            b2.append("## Direkt kopplade krav och TK")
            explicit = {e.target for e in graph.out_edges.get(nid, [])}
            explicit.update(x for tf in linked(graph,nid,'test_refs') for x in linked(graph,tf,'verifies'))
            for r in reqs:
                if graph.config.get('project_profile') == 'light' and r.get('type') == 'TK' and r['id'] not in explicit:
                    b2.append(f"- **{r['id']}** {r.get('title', '')} (indirekt; läs deep vid påverkan)")
                else:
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
        if shown_tfs:
            b2.append("## Testreferenser (TF; körning enligt verify_cmd)")
            b2.extend(_format_node_brief(graph.nodes[t]) for t in shown_tfs)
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
        b2.append("## Testreferenser (TF; granska utfall för ändringen)")
        if shown_tfs:
            b2.extend(_format_node_brief(graph.nodes[t]) for t in shown_tfs)
        else:
            b2.append("- Inga kopplade TF.")
        b2.append("")
        b2.append("## Ändrade filer")
        b2.append(review_files(graph.root, args.base))
        b2.append("Läs relevanta ändringar med git diff <bas>...HEAD -- <fil> och kontrollera lokala ändringar separat.")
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
