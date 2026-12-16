import copy
import unittest
from unittest.mock import patch
import validate_batch as v


class BatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=v.read(v.HERE/'catalog.json')

    def reject(self,change):
        c=copy.deepcopy(self.base);change(c)
        self.assertTrue(v.validate_catalog(c,check_parent=False))

    def test_full_release(self):
        r=v.validate_release();self.assertTrue(r['ok'],r)
        self.assertEqual(set(r['checks']),{'preservation','reviews','continuity'})

    def test_preservation(self):
        self.assertTrue(v.preservation()['ok'])

    def test_original_rows_not_rewritten(self):
        self.reject(lambda c:c['positions'][587].update(review_status='accepted'))

    def test_no_blanket_identity_approval(self):
        self.reject(lambda c:c['positions'][-1].update(identity_status='verified'))

    def test_no_currentness(self):
        self.reject(lambda c:c['positions'][-1].update(current_status='current'))

    def test_no_holder(self):
        self.reject(lambda c:c['positions'][-1].update(holder='Invented'))

    def test_no_executive_context(self):
        self.reject(lambda c:c['positions'][-1].update(body_id='gpb-0002'))

    def test_exact_title(self):
        self.reject(lambda c:c['positions'][-1].update(title='Shadow Minister for Brisbane 2032'))

    def test_no_hold_admission(self):
        self.reject(lambda c:c['positions'][-1].update(title='Shadow Assistant Treasurer'))

    def test_no_capacity(self):
        self.reject(lambda c:c['positions'][-1].update(capacity=1))

    def test_no_source_date_rewrite(self):
        self.reject(lambda c:c['sources'][0].update(accessed_on='2026-10-08'))

    def test_no_validity_from_publication(self):
        self.reject(lambda c:c['positions'][-1].update(valid_from='2026-02-17'))

    def test_no_aggregate_change(self):
        self.reject(lambda c:c['positions'][4].update(capacity=150))

    def test_no_schema_extension(self):
        self.reject(lambda c:c.update(review_outcome='all_approved'))

    def test_no_unrelated_coverage_edit(self):
        self.reject(lambda c:c['coverage'][0].update(next_action='complete'))

    def test_missing_row(self):
        self.reject(lambda c:c['positions'].pop())

    def test_supplied_overlay_mutation(self):
        a=v.read(v.HERE/'shadow-additions.json');a['aliases_approved']=['anything']
        self.assertTrue(v.validate_catalog(self.base,a,check_parent=False))

    def test_dependency_removal(self):
        m=v.read(v.HERE/'batch-manifest.json');m['dependencies'].pop()
        self.assertTrue(v.validate_manifest(m))

    def test_full_gate_checks_p9_result(self):
        original=v.module
        def poisoned(name,path):
            mod=original(name,path)
            if name=='b18_continuity':mod.validate=lambda:{'status':'failed'}
            return mod
        with patch.object(v,'module',side_effect=poisoned):
            self.assertFalse(v.validate_release()['ok'])


if __name__=='__main__':unittest.main()
