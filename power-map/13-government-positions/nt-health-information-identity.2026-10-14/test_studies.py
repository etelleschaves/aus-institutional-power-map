import unittest
import validate_studies as v


class StudyTests(unittest.TestCase):
    def setUp(self):
        self.docs = {name: v.read(v.HERE / name / 'study.json') for name in v.EXPECTED.values()}
        self.framework = v.read(v.HERE / 'legal-framework.json')
        self.index = v.read(v.HERE / 'recommendations.json')

    def test_valid_studies_and_index(self):
        for decision_id, name in v.EXPECTED.items():
            self.assertEqual(v.validate_study(self.docs[name], decision_id, self.framework), [])
        self.assertEqual(v.validate_index(self.index, self.docs), [])

    def test_no_inferred_approval(self):
        self.docs['health']['recommendation']['user_decision'] = 'accepted'
        self.assertIn('Decision is not pending/unapplied', v.validate_study(self.docs['health'], 'NTH1', self.framework))

    def test_no_application(self):
        self.docs['information']['recommendation']['applied'] = True
        self.assertIn('Unexpected approval/application', v.validate_study(self.docs['information'], 'NTI1', self.framework))

    def test_evidence_must_resolve(self):
        self.docs['health']['recommendation']['evidence'][0]['source_id'] = 'missing-source'
        self.assertIn('Unknown source reference', v.validate_study(self.docs['health'], 'NTH1', self.framework))

    def test_cannot_drop_alternative(self):
        self.docs['information']['alternatives'] = []
        self.assertIn('Missing study content: alternatives', v.validate_study(self.docs['information'], 'NTI1', self.framework))

    def test_alternatives_must_differ(self):
        self.docs['health']['alternatives'] = [self.docs['health']['alternatives'][0]] * 2
        self.assertIn('Contrasting identity alternatives required', v.validate_study(self.docs['health'], 'NTH1', self.framework))

    def test_boundary_cannot_disappear(self):
        del self.docs['health']['boundaries']['catalogue_changed']
        self.assertIn('Boundary must explicitly remain false', v.validate_study(self.docs['health'], 'NTH1', self.framework))

    def test_framework_evidence_must_resolve(self):
        self.framework['rules'][0]['evidence'][0]['source_id'] = 'missing-source'
        ids = {s['id'] for s in self.framework['sources']}
        self.assertIn('Unknown source reference', v.validate_evidence_and_boundaries(self.framework, ids))

    def test_cannot_drop_decision(self):
        self.index['rows'].pop()
        self.assertIn('Index decision coverage mismatch', v.validate_index(self.index, self.docs))

    def test_scope_must_match(self):
        self.index['rows'][0]['proposed_scope'] = 'Merge all offices'
        self.assertIn('Proposed scope mismatch', v.validate_index(self.index, self.docs))

    def test_no_hold_release(self):
        self.index['holds_released'] = ['C3']
        self.assertIn('Hold release not permitted', v.validate_index(self.index, self.docs))

    def test_cannot_drop_nt4_question(self):
        self.index['retained_nt4_identity_questions'].pop()
        self.assertIn('NT4 question coverage mismatch', v.validate_index(self.index, self.docs))


if __name__ == '__main__':
    unittest.main()
