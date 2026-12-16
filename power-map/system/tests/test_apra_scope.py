import json
import unittest

from power_map.apra_scope import build_scope_from_rows, registrations_from_scope


class ApraScopeTests(unittest.TestCase):
    def test_builds_mysuper_registration_scope_without_contact_fields(self):
        rse_rows = [
            {
                "Fund ABN": "11111111111",
                "Registration Number": "R1000001",
                "Fund Name": "Example One",
                "Fund Type": "Public offer fund",
                "Fund Status": "Complying",
                "Trustee ABN": "33333333333",
                "Trustee Name": "Trustee One",
                "Licence Number": "L0000001",
                "Class of Licence": "Public offer entity",
                "Contact Person": "Excluded Person",
            },
            {
                "Fund ABN": "22222222222",
                "Registration Number": "R1000002",
                "Fund Name": "Example Two",
                "Fund Type": "Non public offer fund",
                "Fund Status": "Complying",
                "Trustee ABN": "44444444444",
                "Trustee Name": "Trustee Two",
                "Licence Number": "L0000002",
                "Class of Licence": "Non public offer entity",
            },
        ]
        licensee_rows = [
            {"Trustee ABN": "33333333333"},
            {"Trustee ABN": "44444444444"},
        ]
        product_rows = [
            {
                "Registration Number": "R1000001",
                "Product Unique Identifier": "P1",
                "MySuper Product Type": "Generic",
            },
            {
                "Registration Number": "R1000001",
                "Product Unique Identifier": "P2",
                "MySuper Product Type": "Large Employer",
            },
            {
                "Registration Number": "R1000002",
                "Product Unique Identifier": "P3",
                "MySuper Product Type": "Generic",
            },
        ]
        scope = build_scope_from_rows(
            rse_rows=rse_rows,
            licensee_rows=licensee_rows,
            product_rows=product_rows,
            extract_date="2026-09-07",
            workbook_sha256="a" * 64,
        )

        self.assertEqual(registrations_from_scope(scope), {"R1000001", "R1000002"})
        self.assertEqual(scope["coverage"]["selected_rses"], 2)
        self.assertEqual(scope["coverage"]["all_mysuper_products"], 3)
        self.assertEqual(scope["selection"]["multi_product_rses"][0]["product_count"], 2)
        self.assertNotIn("Excluded Person", json.dumps(scope))


if __name__ == "__main__":
    unittest.main()
