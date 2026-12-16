"""Approval boundaries and frozen-evidence regression checks."""
import copy
import unittest
from validate_implementation import HERE, read, validate_approval, validate_preservation


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.value = read(HERE / 'approval.json')

    def test_approval(self):
        self.assertEqual(validate_approval(self.value), [])

    def test_all_five_required(self):
        self.value['decisions'].pop()
        self.assertTrue(validate_approval(self.value))

    def test_each_boundary(self):
        for key in self.value['boundaries']:
            a = copy.deepcopy(self.value)
            a['boundaries'][key] = 1 if key == 'individual_identity_cases_approved' else True
            with self.subTest(key=key): self.assertTrue(validate_approval(a))

    def test_no_reviewer_impersonation(self):
        self.value['actor']['reviewer_codename'] = 'P'
        self.assertTrue(validate_approval(self.value))

    def test_review_hash(self):
        self.value['approved_review']['sha256'] = '0' * 64
        self.assertTrue(validate_approval(self.value))

    def test_no_timestamp_invention(self):
        self.value['recorded_at'] = '2026-10-07T12:00:00Z'
        self.assertTrue(validate_approval(self.value))

    def test_no_boolean_numeric_equivalence(self):
        self.value['boundaries']['individual_identity_cases_approved'] = False
        self.assertTrue(validate_approval(self.value))

    def test_preservation(self):
        self.assertTrue(validate_preservation()['ok'])

    def test_dropped_receipt(self):
        value = read(HERE / 'preservation-baseline.json')
        value['receipts'].pop()
        self.assertFalse(validate_preservation(value)['ok'])

    def test_outside_reference(self):
        value = read(HERE / 'preservation-baseline.json')
        value['receipts'][0]['path'] = '/private/tmp/untrusted'
        self.assertFalse(validate_preservation(value)['ok'])


if __name__ == '__main__':
    unittest.main()
