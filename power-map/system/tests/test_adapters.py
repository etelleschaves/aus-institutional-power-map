import io
import unittest
from pathlib import Path
from zipfile import ZipFile

from power_map.adapters import (
    ApraGovernanceAdapter,
    ApraMySuperAdapter,
    ApraRseAdapter,
    TreasuryConsultationAdapter,
)
from power_map.adapters.base import AdapterError


FIXTURES = Path(__file__).resolve().parent / "fixtures"


class ApraAdapterTests(unittest.TestCase):
    def test_parses_real_register_shape(self):
        payload = (FIXTURES / "apra-rse-register-sample.xml").read_bytes()
        result = ApraRseAdapter().parse(payload)
        self.assertEqual(result.source_metadata["extract_date"], "2026-09-07")
        self.assertEqual(result.source_metadata["parsed_record_count"], 2)
        self.assertEqual(result.records[0].payload["external_ids"][0]["value"], "R1001693")
        self.assertEqual(result.records[0].payload["entity_subtypes"], ["superannuation_entity"])
        self.assertNotIn("address", result.records[0].payload)

    def test_parses_zip_wrapper(self):
        xml = (FIXTURES / "apra-rse-register-sample.xml").read_bytes()
        buffer = io.BytesIO()
        with ZipFile(buffer, "w") as archive:
            archive.writestr("rse_list_fixture.xml", xml)
        result = ApraRseAdapter().parse(buffer.getvalue())
        self.assertEqual(len(result.records), 2)

    def test_filters_an_explicit_registration_scope(self):
        payload = (FIXTURES / "apra-rse-register-sample.xml").read_bytes()
        result = ApraRseAdapter().parse(
            payload,
            registration_scope={"R1004489"},
            selection_scope_id="test-mysuper-scope",
        )
        self.assertEqual([record.source_external_key for record in result.records], ["rse:R1004489"])
        self.assertEqual(result.source_metadata["parsed_record_count"], 2)
        self.assertEqual(result.source_metadata["selected_record_count"], 1)
        self.assertEqual(result.source_metadata["excluded_record_count"], 1)

    def test_rejects_scope_registration_absent_from_xml(self):
        payload = (FIXTURES / "apra-rse-register-sample.xml").read_bytes()
        with self.assertRaisesRegex(AdapterError, "R9999999"):
            ApraRseAdapter().parse(payload, registration_scope={"R9999999"})

    def test_rejects_declared_count_mismatch(self):
        payload = (FIXTURES / "apra-rse-register-sample.xml").read_bytes().replace(
            b'RecordCount="2"', b'RecordCount="3"'
        )
        with self.assertRaises(AdapterError):
            ApraRseAdapter().parse(payload)


class ApraGovernanceAdapterTests(unittest.TestCase):
    def _rows(self):
        licensee = {
            "Trustee ABN": "94006457987",
            "Trustee Name": "AustralianSuper Pty Ltd",
            "Licence Number": "L0001291",
            "Class of Licence": "Public offer entities",
        }
        rse_rows = [
            {
                "Fund ABN": "65714394898",
                "Registration Number": "R1001693",
                "Fund Name": "AustralianSuper",
                **licensee,
            },
            {
                "Fund ABN": "64971749321",
                "Registration Number": "R1004489",
                "Fund Name": "HESTA",
                **licensee,
            },
        ]
        return rse_rows, [licensee]

    def test_builds_unique_licensee_and_one_responsibility_per_rse(self):
        rse_rows, licensees = self._rows()
        result = ApraGovernanceAdapter.build_result_from_rows(
            rse_rows=rse_rows,
            licensee_rows=licensees,
            registration_scope={"R1001693", "R1004489"},
            selection_scope_id="test-scope",
            extract_date="2026-09-07",
        )
        self.assertEqual(result.source_metadata["selected_licensee_count"], 1)
        self.assertEqual(result.source_metadata["relationship_count"], 2)
        self.assertEqual(
            [record.proposed_record_type for record in result.records],
            ["entity", "relationship", "relationship"],
        )
        self.assertEqual(result.records[1].payload["predicate"], "RESPONSIBLE_FOR")
        self.assertEqual(
            result.records[1].payload["qualifiers"]["role"], "RSE trustee/licensee"
        )
        self.assertNotIn("address", str(result.records).lower())

    def test_rejects_rse_licensee_field_mismatch(self):
        rse_rows, licensees = self._rows()
        rse_rows[0]["Trustee Name"] = "Different Trustee"
        with self.assertRaisesRegex(AdapterError, "Trustee Name"):
            ApraGovernanceAdapter.build_result_from_rows(
                rse_rows=rse_rows,
                licensee_rows=licensees,
                registration_scope={"R1001693", "R1004489"},
                selection_scope_id="test-scope",
                extract_date="2026-09-07",
            )


class ApraMySuperAdapterTests(unittest.TestCase):
    def _rows(self):
        return [
            {
                "Trustee Name": "AustralianSuper Pty Ltd",
                "Trustee ABN": "94006457987",
                "Fund Name": "AustralianSuper",
                "Fund ABN": "65714394898",
                "Registration Number": "R1001693",
                "Fund Type": "Public offer fund",
                "Current MySuper Product Name": "AustralianSuper MySuper",
                "Product Unique Identifier": "65714394898856",
                "MySuper Product Type": "Generic",
            },
            {
                "Trustee Name": "H.E.S.T. Australia Ltd.",
                "Trustee ABN": "66006818695",
                "Fund Name": "HESTA",
                "Fund ABN": "64971749321",
                "Registration Number": "R1004489",
                "Fund Type": "Public offer fund",
                "Current MySuper Product Name": "HESTA MySuper",
                "Product Unique Identifier": "64971749321001",
                "MySuper Product Type": "Generic",
            },
        ]

    def test_builds_products_and_one_offer_relationship_per_product(self):
        result = ApraMySuperAdapter.build_result_from_rows(
            product_rows=self._rows(),
            registration_scope={"R1001693", "R1004489"},
            selection_scope_id="test-scope",
            extract_date="2026-09-07",
            expected_product_count=2,
        )
        self.assertEqual(result.source_metadata["product_count"], 2)
        self.assertEqual(result.source_metadata["relationship_count"], 2)
        self.assertEqual(
            [record.proposed_record_type for record in result.records],
            ["entity", "relationship", "entity", "relationship"],
        )
        self.assertEqual(result.records[0].payload["entity_type"], "product")
        self.assertEqual(result.records[0].payload["entity_subtypes"], ["mysuper_product"])
        self.assertEqual(
            result.records[0].payload["external_ids"][0]["value"], "64971749321001"
        )
        self.assertEqual(result.records[1].payload["predicate"], "OFFERS")
        self.assertEqual(result.records[1].payload["qualifiers"]["as_of"], "2026-09-07")
        self.assertNotIn("employer", str(result.records).lower())

    def test_rejects_duplicate_product_identifier(self):
        rows = self._rows()
        rows[1]["Product Unique Identifier"] = rows[0]["Product Unique Identifier"]
        with self.assertRaisesRegex(AdapterError, "Duplicate APRA Product Unique Identifier"):
            ApraMySuperAdapter.build_result_from_rows(
                product_rows=rows,
                registration_scope={"R1001693", "R1004489"},
                selection_scope_id="test-scope",
                extract_date="2026-09-07",
            )


class TreasuryAdapterTests(unittest.TestCase):
    def test_parses_consultation_timeline_and_options(self):
        payload = (FIXTURES / "treasury-performance-test-consultation-sample.html").read_bytes()
        result = TreasuryConsultationAdapter().parse(
            payload, canonical_url="https://consult.treasury.gov.au/c2026-763205"
        )
        self.assertEqual(result.source_metadata["opened"], "2026-05-07")
        self.assertEqual(result.source_metadata["closed"], "2026-06-19")
        self.assertEqual(result.source_metadata["option_count"], 4)
        self.assertEqual([record.proposed_record_type for record in result.records], ["entity", "event", "event"])
        self.assertEqual(result.records[0].payload["external_ids"][0]["value"], "c2026-763205")

    def test_reports_javascript_shell_as_acquisition_error(self):
        payload = (
            b"<noscript>You need to enable JavaScript to view this website.</noscript>"
            b'<div id="app"></div>'
        )
        with self.assertRaisesRegex(AdapterError, "rendered consultation DOM"):
            TreasuryConsultationAdapter().parse(
                payload, canonical_url="https://consult.treasury.gov.au/c2026-763205"
            )


if __name__ == "__main__":
    unittest.main()
