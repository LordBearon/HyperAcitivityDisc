"""Regression tests for the method engine's boundaries and scale."""
import contextlib
import io
import unittest
from test_work import work, run_cli, create_minimal_repo, write_yaml, REPO_ROOT
import yaml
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

    def test_report_distinguishes_direct_and_shared_test_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = create_minimal_repo(Path(tmp))
            path = root / 'matrix/deliveries/LEV-01-core.yaml'
            rows = yaml.safe_load(path.read_text())
            next(n for n in rows if n['id'] == 'EV-001').update(status='verified', result='pass')
            write_yaml(path, rows)
            rc, out, err = run_cli('report', root=root)
            self.assertEqual(rc, 0, err)
            self.assertIn('| Direkt EV (status/utfall) | Övriga EV via TF (status/utfall) |', out)
            cells = {}
            for line in out.splitlines():
                if line.startswith('| '):
                    parts = [part.strip() for part in line.strip('|').split('|')]
                    cells[parts[2]] = parts
            self.assertEqual(cells['T-001'][4:7], ['TF-001', 'EV-001 (verified/pass)', '–'])
            self.assertEqual(cells['T-002'][4:7], ['TF-001', '–', 'EV-001 (verified/pass)'])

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

    def test_plan_excludes_in_review_and_next_shows_unlock_hints(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = create_minimal_repo(Path(tmp))
            lev_path = root / 'matrix/deliveries/LEV-01-core.yaml'
            rows = yaml.safe_load(lev_path.read_text())
            for node in rows:
                if node['id'] == 'LEV-01':
                    node['status'] = 'active'
                elif node['id'] == 'T-001':
                    node['status'] = 'in_review'
                elif node['id'] == 'T-002':
                    node['status'] = 'draft'
                    node['depends_on'] = []
            write_yaml(lev_path, rows)
            changes_path = root / 'matrix/changes.yaml'
            write_yaml(changes_path, [{
                'id': 'AVV-001',
                'type': 'AVV',
                'title': 'Trasigt prov',
                'summary': 'Reproducerat fel.',
                'status': 'open',
                'blocks': ['T-002'],
            }])

            rc, plan_out, err = run_cli('plan', '--delivery', 'LEV-01', root=root)
            self.assertEqual(rc, 0, err)
            self.assertIn('Pågående / i granskning (1):', plan_out)
            self.assertIn('T-001 [in_review]', plan_out)
            runnable_line = next(l for l in plan_out.splitlines() if l.startswith('- **Körbara spår'))
            self.assertNotIn('T-001', runnable_line)

            rc, next_out, err = run_cli('next', root=root)
            self.assertEqual(rc, 0, err)
            self.assertIn('## Närmast att låsa upp', next_out)
            self.assertIn('T-001 [in_review]', next_out)
            self.assertIn('AVV-001 (Trasigt prov)', next_out)

    def test_measure_falls_back_cleanly_without_tiktoken(self):
        import builtins
        import argparse
        real_import = builtins.__import__

        def block_tiktoken(name, *args, **kwargs):
            if name == 'tiktoken':
                raise ImportError('no tiktoken')
            return real_import(name, *args, **kwargs)

        with tempfile.TemporaryDirectory() as tmp:
            root = create_minimal_repo(Path(tmp))
            graph = work.load_graph(root)
            out = io.StringIO()
            builtins.__import__ = block_tiktoken
            try:
                with contextlib.redirect_stdout(out):
                    rc = work.cmd_measure(graph, argparse.Namespace(id='T-001', base='HEAD', encoding='o200k_base'))
            finally:
                builtins.__import__ = real_import
            self.assertEqual(rc, 0)
            text = out.getvalue()
            self.assertIn('tiktoken saknas', text)
            self.assertIn('T-001 lean ', text)
            self.assertIn('byte', text)
            self.assertIn('(uppskattning)', text)
