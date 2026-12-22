"""Mutation tests for the actual project and isolated delivery decisions."""
import unittest
from pathlib import Path
import tempfile
import yaml
from test_work import work, run_cli, write_yaml, create_minimal_repo, REPO_ROOT


class Gates(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = create_minimal_repo(Path(tmp.name), active_delivery=True)
        self.path = self.root / 'matrix/deliveries/LEV-01-core.yaml'
        self.rows = yaml.safe_load(self.path.read_text())
        self.by_id = {i['id']: i for i in self.rows}

    def check(self, expected):
        write_yaml(self.path, self.rows)
        rc, out, _ = run_cli('validate', root=self.root)
        self.assertEqual(rc, 1, out)
        self.assertIn(expected, out)

    def test_no_missing_plan(self):
        self.rows[:] = [r for r in self.rows if r['type'] not in ('T','EV')]
        self.check('G0:')

    def test_task_needs_review(self):
        self.by_id['T-001']['status'] = 'done'
        self.check('G2:')
        self.by_id['EV-001'].update(status='verified',revision='aabbccd',result='pass',
                                  review_ref='PR-4',delivery='LEV-01')
        write_yaml(self.path, self.rows)
        self.assertEqual(run_cli('validate',root=self.root)[0],0)

    def test_no_premature_story(self):
        self.by_id['US-001']['status']='done'
        self.check('G3:')

    def test_no_premature_delivery(self):
        self.by_id['LEV-01']['status']='done'
        self.check('G4:')
        self.check('G5:')

    def test_missing_bootstrap_evidence(self):
        p = self.root / 'matrix/deliveries/LEV-00-bootstrap.yaml'
        write_yaml(p,[n for n in yaml.safe_load(p.read_text()) if n['type']!='EV'])
        self.check('T-000 G2:')

    def test_open_case_is_visible_and_blocks_next(self):
        write_yaml(self.root/'matrix/changes.yaml',[dict(id='AVV-009',type='AVV',
            summary='Öppet fel',status='open',blocks=['TF-001'])])
        self.assertNotIn('T-001',run_cli('next',root=self.root)[1])
        for cmd in [('slice','T-001','--profile','lean'),('impact','TF-001'),('report',),('plan',)]:
            self.assertIn('AVV-009',run_cli(*cmd,root=self.root)[1])
        self.by_id['T-001']['resolves']=['AVV-009']
        write_yaml(self.path,self.rows)
        self.assertIn('T-001',run_cli('next',root=self.root)[1])

    def test_real_matrix_coverage(self):
        g = work.load_graph(REPO_ROOT)
        self.assertFalse(work.baseline_gaps(g))
        self.assertEqual(len(work.portfolio(g,'US','LEV-02')),10)
        self.assertEqual(len(work.portfolio(g,'T','LEV-02')),10)
        self.assertIn('TF-087',work.linked(g,'T-016','test_refs'))
        if (REPO_ROOT/'src/vyer/wheel.js').exists():
            self.assertIn('src/export/index.js',work.module_users(g,'T-016'))
        for lid in ('LEV-01','LEV-02'):
            g.nodes[lid]['status']='done'
            self.assertTrue(any(lid+' G4:' in e for e in work.gates(g)))

    def test_pending_baseline(self):
        p = self.root/'matrix/config.yaml'
        write_yaml(p,dict(yaml.safe_load(p.read_text()),baseline='pending'))
        self.check('G1:')
        self.assertNotIn('T-001',run_cli('next',root=self.root)[1])
