"""Regression tests for the method engine's boundaries and scale."""
import contextlib
import io
import unittest
from test_work import work, run_cli, create_minimal_repo, REPO_ROOT
from pathlib import Path
import tempfile


class EngineBoundaries(unittest.TestCase):
    def test_checklist_comes_from_method(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = create_minimal_repo(Path(tmp))
            path = root / 'docs/method.md'
            original = path.read_text()
            path.write_text(original.replace('Fixture: arkitekturunderlag.', 'Unique canonical wording.'))
            rc, out, err = run_cli('context', '--phase', 'arch', root=root)
            self.assertEqual(rc, 0, err)
            self.assertEqual(out.count('Unique canonical wording.'), 1)
            path.write_text(original.replace('<!-- ARCH-CHECKLIST:END -->', ''))
            rc, _, err = run_cli('context', '--phase', 'arch', root=root)
            self.assertEqual(rc, 1)
            self.assertIn('arkitekturchecklista', err)

    def test_deep_dependency_chain_and_cycle(self):
        # A long valid chain must not depend on Python's recursion limit.
        graph = work.MatrixGraph(REPO_ROOT, {})
        for i in range(1500):
            nid = f'T-{i:04}'
            graph.nodes[nid] = dict(id=nid, type='T', status='rejected', summary='Synthetic')
            if i:
                predecessor = f'T-{i-1:04}'
                edge = work.Edge(predecessor, 'depends_on', nid)
                graph.out_edges[predecessor].append(edge)
                graph.in_edges[nid].append(edge)
                graph.nodes[predecessor]['depends_on'] = [nid]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(work.cmd_validate(graph, None), 0)
        edge = work.Edge('T-1499', 'depends_on', 'T-1497')
        graph.out_edges[edge.source].append(edge)
        graph.in_edges[edge.target].append(edge)
        graph.nodes[edge.source]['depends_on'] = [edge.target]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(work.cmd_validate(graph, None), 1)
        self.assertIn('T-1497 -> T-1498 -> T-1499 -> T-1497', out.getvalue())
