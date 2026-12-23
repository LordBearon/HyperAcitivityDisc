"""Repository scope checks and reverse import lookup."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from pathlib import PurePosixPath
import argparse
import fnmatch
import re
import subprocess
import sys
from .graph import MatrixGraph


SPIKE_IMPORT_PATTERNS = [
    re.compile(r"^\s*(?:from|import)\s+spikes(?:\.|\b)", re.MULTILINE),
    re.compile(r"""(?:from|import|require\s*\()\s*['"](?:\.\.?/)*spikes/""", re.MULTILINE),
    re.compile(r"""import\s*\(\s*['"](?:\.\.?/)*spikes/""", re.MULTILINE),
]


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


def review_files(root: Path, base: str) -> str:
    """List committed and local changes without loading patch bodies."""
    def git(*args):
        return subprocess.check_output(
            ["git", "-c", "core.quotePath=false", *args], cwd=root,
            text=True, stderr=subprocess.DEVNULL,
        ).strip()

    try:
        committed = git("diff", "--name-status", "--end-of-options", f"{base}...HEAD", "--")
    except (OSError, subprocess.CalledProcessError):
        committed = "VARNING: Git-jämförelsen misslyckades. Kontrollera --base och Git-historiken."
    try:
        local = git("diff", "--name-status", "HEAD", "--")
        new = git("ls-files", "--others", "--exclude-standard")
    except (OSError, subprocess.CalledProcessError):
        return committed + "\nLokala ändringar kunde inte kontrolleras."
    parts = [committed or "Inga committade ändringar mot basen."]
    if local:
        parts.append("Lokala ändringar:\n" + local)
    if new:
        parts.append("Ospårade filer:\n" + new)
    return "\n".join(parts)


def cmd_check_scope(graph: MatrixGraph, args: argparse.Namespace) -> int:
    ids = [args.task_id] if isinstance(args.task_id, str) else args.task_id
    tid = "+".join(ids)
    if not ids or len(ids) != len(set(ids)):
        print("FEL: Ogiltig Task-lista.", file=sys.stderr)
        return 1
    write_scope = []
    deliveries = set()
    for task_id in ids:
        node = graph.nodes.get(task_id, {})
        if node.get("type") != "T" or not node.get("write_scope"):
            print(f"FEL: Task '{task_id}' saknas eller saknar write_scope.", file=sys.stderr)
            return 1
        write_scope.extend(node["write_scope"])
        deliveries.add(node.get("delivery"))
    if len(deliveries) != 1:
        print("FEL: Tasks måste tillhöra samma leverans.", file=sys.stderr)
        return 1

    base = args.base
    changed_set: set[str] = set()
    git_cmds = [
        (["git", "diff", "--no-renames", "--name-only", "-z", f"{base}...HEAD"], True),
        (["git", "diff", "--no-renames", "--name-only", "-z", "HEAD"], False),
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
        if f.startswith("matrix/") or not any(glob_matches(f, pat) for pat in write_scope):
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
