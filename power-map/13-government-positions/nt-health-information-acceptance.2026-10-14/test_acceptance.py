import unittest
import validate_acceptance as v


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.approval = v.read(v.HERE / 'approval.json')
        self.ledger = v.read(v.HERE / 'acceptance-ledger.json')

    def check(self, message):
        self.assertIn(message, v.validate_ledger(self.ledger, self.approval))

    def test_exact_acceptance(self):
        self.assertEqual(v.validate_ledger(self.ledger, self.approval), [])

    def test_missing_decision(self):
        self.ledger['rows'].pop()
        self.check('Decision coverage mismatch')

    def test_scope_drift(self):
        self.ledger['rows'][0]['accepted_scope'] = 'Merge all offices'
        self.check('Accepted scope drift')

    def test_pending_is_really_resolved(self):
        self.ledger['remaining_pending_research_comparisons_in_this_package'] = ['health_commissioner_cross_time_identity']
        self.check('Research comparisons not resolved exactly')

    def test_cannot_resolve_substantive_question(self):
        self.ledger['rows'][0]['retained_unresolved'].pop()
        self.check('Substantive questions changed')

    def test_wrong_resolution_pointer(self):
        self.ledger['rows'][0]['resolved_pending_items'][0]['source_pointer'] = '/recommendation/unresolved/1'
        self.check('Approval-only resolution mismatch')

    def test_trigger_retained(self):
        self.ledger['rows'][1]['reconsideration_trigger'] = ''
        self.check('Reconsideration trigger changed')

    def test_source_limit_retained(self):
        self.ledger['rows'][0]['retained_source_limits'][0]['visual_status'] = 'all_pages_verified'
        self.check('Source limits changed')

    def test_wrong_actor(self):
        self.approval['approval_actor'] = 'P'
        self.check('Wrong approval actor')

    def test_no_application(self):
        self.ledger['rows'][0]['canonical_applied'] = True
        self.check('Application boundary crossed')

    def test_global_holds_retained(self):
        self.ledger['retained_global_holds'].pop()
        self.check('Global holds changed')


if __name__ == '__main__':
    unittest.main()
