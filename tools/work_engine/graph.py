"""Graph loading, edge lookup and shared traversal."""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from dataclasses import field
from pathlib import Path
from typing import Any
import yaml
from .schema import DONE_STATUSES, RELATION_SCHEMA, VALID_NODE_TYPES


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


def is_done(node: dict[str, Any]) -> bool:
    return str(node.get("status", "")).lower() in DONE_STATUSES


def is_rejected(node: dict[str, Any] | None) -> bool:
    return bool(node) and str(node.get("status", "")).lower() == "rejected"


def is_bootstrap_delivery(node: dict[str, Any] | None) -> bool:
    return bool(node) and (bool(node.get("bootstrap")) or node.get("id") == "LEV-00")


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


def linked(g, obj, rel):
    return {e.target for e in g.out_edges.get(obj, []) if e.relation == rel}


def incoming(g, obj, rel):
    return {e.source for e in g.in_edges.get(obj, []) if e.relation == rel
            and not is_rejected(g.nodes.get(e.source))}


def portfolio(g, kind, delivery=None):
    return sorted(k for k, n in g.nodes.items() if n['type'] == kind and
                  not is_rejected(n) and (delivery is None or n.get('delivery') == delivery))
