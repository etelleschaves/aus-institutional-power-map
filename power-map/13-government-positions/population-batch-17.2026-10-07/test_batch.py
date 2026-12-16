import copy
import unittest
from unittest.mock import patch
from validate_batch import HERE, read, validate_catalog, validate_release, validate_manifest


class CatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = read(HERE / 'catalog.json')

    def test_real_parent_chain(self):
        self.assertEqual(validate_catalog(self.original), [])

    def reject(self, fn):
        value = copy.deepcopy(self.original)
        fn(value)
        self.assertTrue(validate_catalog(value, check_parent=False))

    def test_inherited_position(self):
        self.reject(lambda c: c['positions'][4].update(title='Rewritten aggregate'))

    def test_inherited_template(self):
        self.reject(lambda c: c['role_types'][0].update(label='Changed'))

    def test_executive_context(self):
        self.reject(lambda c: c['positions'][-1].update(body_id='gpb-0002'))

    def test_exec_facet(self):
        self.reject(lambda c: c['positions'][-1].update(function_facets=['political_executive']))

    def test_strip_shadow(self):
        self.reject(lambda c: c['positions'][-1].update(title='Minister'))

    def test_currentness(self):
        self.reject(lambda c: c['positions'][-1].update(current_status='current'))

    def test_validity(self):
        self.reject(lambda c: c['positions'][-1].update(valid_from='2026-02-17'))

    def test_capacity(self):
        self.reject(lambda c: c['positions'][-1].update(capacity=1))

    def test_no_house_position_admission(self):
        self.reject(lambda c: c['positions'].append(copy.deepcopy(c['positions'][4])))

    def test_no_coverage_promotion(self):
        self.reject(lambda c: c['coverage'][0].update(status='complete'))

    def test_no_coverage_drop(self):
        self.reject(lambda c: c['coverage'].pop())

    def test_no_read_upgrade(self):
        self.reject(lambda c: next(s for s in c['sources'] if s['access_state']=='unavailable').update(access_state='html_read'))

    def test_no_new_top_level_field(self):
        self.reject(lambda c: c.update(holders=[]))

    def test_no_scope_expansion(self):
        self.reject(lambda c: c['scope'].update(canonical_import_authorized=True))

    def test_release_checks_all_sidecars(self):
        result = validate_release()
        self.assertTrue(result['ok'], result)
        self.assertEqual(set(result['checks']), {'implementation','shadow','house'})

    def test_missing_manifest_dependency(self):
        value = read(HERE / 'batch-manifest.json')
        value['dependencies'].pop()
        self.assertTrue(validate_manifest(value))

    def test_manifest_cannot_authorize_apply(self):
        value = read(HERE / 'batch-manifest.json')
        value['boundaries']['canonical_import_authorized'] = True
        self.assertTrue(validate_manifest(value))

    def test_release_rejects_sidecar_failure(self):
        import validate_batch
        real = validate_batch.module
        def poisoned(name, path):
            loaded = real(name, path)
            if name == 'b17_release_house':
                loaded.validate = lambda: {'status': 'failed'}
            return loaded
        with patch('validate_batch.module', side_effect=poisoned):
            self.assertFalse(validate_release()['ok'])


if __name__ == '__main__':
    unittest.main()
