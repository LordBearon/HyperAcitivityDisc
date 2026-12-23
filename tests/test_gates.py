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

    def assert_valid(self):
        write_yaml(self.path, self.rows)
        rc, out, _ = run_cli('validate', root=self.root)
        self.assertEqual(rc, 0, out)

    def test_task_needs_direct_review_not_all_planned_tests(self):
        self.by_id['T-001']['status'] = 'done'
        ev = self.by_id['EV-001']
        ev.update(status='verified',revision='aabbccd',result='pass',
                  review_ref='PR-4',delivery='LEV-01',evidences=['TF-001'])
        self.check('T-001 G2:')
        ev['evidences'] = ['T-001']
        for field, invalid in [('status','draft'), ('result','partial'),
                               ('revision',''), ('review_ref',''), ('delivery','LEV-00')]:
            with self.subTest(field=field):
                original = ev[field]
                ev[field] = invalid
                self.check('T-001 G2:')
                ev[field] = original
        # The Task is reviewed, but its linked TF is still planned.
        self.assert_valid()

    def test_story_needs_completed_tasks_and_one_verified_representative_case(self):
        case = self.by_id['TF-001']
        self.rows.append(dict(case,id='TF-002'))
        self.by_id['T-001']['test_refs'].append('TF-002')
        self.by_id['T-001']['status'] = 'done'
        self.by_id['US-001']['status'] = 'done'
        case['status'] = 'done'
        ev = self.by_id['EV-001']
        ev.update(status='verified',revision='aabbccd',result='pass',
                  review_ref='PR-4',delivery='LEV-01',evidences=['T-001','TF-001'])

        self.check('US-001 G3:')  # T-002 has not been completed.
        self.by_id['T-002']['status'] = 'done'
        ev['evidences'].append('T-002')
        ev['evidences'].remove('TF-001')
        self.check('US-001 G3:')  # Reviewed Tasks cannot substitute for a reviewed TF.
        test_ev = dict(ev,id='EV-002',evidences=['TF-001'])
        self.rows.append(test_ev)
        for field, invalid in [('status','draft'), ('result','fail'),
                               ('review_ref',''), ('delivery','LEV-00')]:
            with self.subTest(field=field):
                original = test_ev[field]
                test_ev[field] = invalid
                self.check('US-001 G3:')
                test_ev[field] = original
        self.assert_valid()  # The other linked test still awaits full delivery verification.

        self.by_id['LEV-01']['status'] = 'awaiting_acceptance'
        self.check('LEV-01 G4: kvarstår TF-002')

    def test_story_rejects_unrelated_or_wrong_delivery_test(self):
        self.by_id['T-001']['status'] = 'done'
        self.by_id['T-002']['status'] = 'done'
        self.by_id['US-001']['status'] = 'done'
        ev = self.by_id['EV-001']
        ev.update(status='verified',revision='aabbccd',result='pass',
                  review_ref='PR-4',delivery='LEV-01',evidences=['T-001','T-002'])
        unrelated = dict(self.by_id['TF-001'],id='TF-002',status='done',validates=['BEH-001'])
        self.rows.append(unrelated)
        self.rows.append(dict(ev,id='EV-002',evidences=['TF-002']))
        self.check('US-001 G3:')
        # A reviewed generic test validates two stories, but is not US-001's selected test.
        other_story = dict(self.by_id['US-001'],id='US-002',ui=False,status='draft',
                           representative_tf='TF-002')
        self.rows.append(other_story)
        self.by_id['T-001']['implements'].append('US-002')
        self.by_id['T-001']['test_refs'].append('TF-002')
        unrelated['validates'] = ['US-001','US-002']
        self.check('US-001 G3:')
        self.rows.pop()
        self.by_id['T-001']['implements'].remove('US-002')
        self.by_id['T-001']['test_refs'].remove('TF-002')
        unrelated['validates'] = ['US-001']
        self.by_id['US-001']['representative_tf'] = 'TF-002'
        self.assert_valid()
        unrelated['delivery'] = 'LEV-00'
        self.rows[-1]['delivery'] = 'LEV-00'
        self.check('US-001 G3:')

    def test_baseline_requires_valid_representative_tf(self):
        story = self.by_id['US-001']
        test = self.by_id['TF-001']
        # Maintain the rest of the baseline chain when corrupting the selected test.
        self.rows.append(dict(test,id='TF-002'))
        self.by_id['T-001']['test_refs'].append('TF-002')
        self.assert_valid()
        for value in (None, ['TF-001'], 'TF-999', 'T-001'):
            with self.subTest(value=value):
                story['representative_tf'] = value
                self.check('G0: US-001 saknar giltigt representativt prov')
        story['representative_tf'] = 'TF-001'
        for field, invalid in [('status','rejected'), ('delivery','LEV-00'),
                               ('validates',['BEH-001'])]:
            with self.subTest(field=field):
                original = test[field]
                test[field] = invalid
                self.check('G0: US-001 saknar giltigt representativt prov')
                test[field] = original
        self.assert_valid()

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
        self.assertGreaterEqual(len(work.portfolio(g,'T','LEV-02')),10)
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
