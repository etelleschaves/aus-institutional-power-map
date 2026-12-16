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
        self.ledger['rows'][1]['accepted_scope'] = 'Merge offices'
        self.check('Accepted scope drift')

    def test_dropped_gap(self):
        self.ledger['rows'][1]['retained_unresolved'] = []
        self.check('Unresolved questions changed')

    def test_wrong_actor(self):
        self.approval['approval_actor'] = 'P'
        self.check('Wrong approval actor')

    def test_catalogue_application(self):
        self.ledger['rows'][0]['catalogue_applied'] = True
        self.check('Application boundary crossed')

    def test_hold_release(self):
        self.ledger['retained_global_holds'].pop()
        self.check('Global holds changed')

    def test_wrong_pointer(self):
        self.ledger['rows'][0]['review_ref']['pointer'] = '/rows/1'
        self.check('Review binding mismatch')


if __name__ == '__main__':
    unittest.main()
