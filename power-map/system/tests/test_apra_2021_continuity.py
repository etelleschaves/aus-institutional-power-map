import copy
import unittest

from power_map.apra_2021_crosswalk import link_apra_2021_product_identifiers
from power_map.apra_2021_product_results import (
    ApraProductResults2021Adapter,
    ApraTestedProducts2021Adapter,
    build_apra_2021_identity_decisions,
    validate_apra_2021_identity_decisions,
)
from power_map.db import POWER_MAP_ROOT, SYSTEM_ROOT


CONTINUITY_REPORT = (
    POWER_MAP_ROOT / "05-phase2" / "reform" / "apra-2021-identifier-continuity.json"
)
HISTORICAL_REGISTER = (
    SYSTEM_ROOT
    / "data/raw/src-apra-mysuper-register-2021/2026/09/dd/"
    "ddc017281d1785fd2ff3dded6383aae621db1bab83afa03f90c94ba1b619de48.xlsx"
)
HISTORICAL_RESULTS = (
    SYSTEM_ROOT
    / "data/raw/src-apra-yfys-results-2021/2026/09/19/"
    "19d93509ac962bbda8ea499add073c44512f9894a1d99dc8eeefbdfa7f555a27.xlsx"
)


def result_row(row, fund, product, product_type="Generic", outcome="Pass"):
    return {
        "source_row": row,
        "RSE Licensee": f"Trustee for {fund}",
        "RSE": fund,
        "MySuper product name": product,
        "MySuper product type": product_type,
        "Pass/Fail Indicator": outcome,
    }


def register_row(
    row,
    fund,
    product,
    identifier,
    product_type="Generic",
    registration="R1000001",
):
    return {
        "source_row": row,
        "Trustee Name": f"Trustee for {fund}",
        "Trustee ABN": "11111111111",
        "Fund Name": fund,
        "Fund ABN": identifier[:11],
        "Registration Number": registration,
        "Fund Type": "Public offer fund",
        "Current MySuper Product Name": product,
        "Product Unique Identifier": identifier,
        "MySuper Product Type": product_type,
    }


class Apra2021ContinuityTests(unittest.TestCase):
    def test_resolves_exact_typed_and_repeated_employer_rows(self):
        historical = [
            result_row(5, "Exact Fund", "Exact Product"),
            result_row(6, "Renamed Fund", "Earlier Label"),
            result_row(
                7,
                "Employer Fund",
                "Employer Product",
                product_type="Large employer",
                outcome="Fail",
            ),
        ]
        contemporaneous = [
            register_row(2, "Exact Fund", "Exact Product", "11111111111111"),
            register_row(3, "Renamed Fund", "Later Label", "22222222222222"),
            register_row(
                4,
                "Employer Fund",
                "Employer Product",
                "33333333333333",
                product_type="Large Employer",
            ),
            register_row(
                5,
                "Employer Fund",
                "Employer Product",
                "33333333333333",
                product_type="Large Employer",
            ),
        ]
        current = [
            register_row(2, "Exact Fund", "Current Exact Label", "11111111111111"),
            register_row(3, "Employer Fund", "Employer Product", "33333333333333"),
        ]

        linked = link_apra_2021_product_identifiers(
            historical, contemporaneous, current
        )

        self.assertEqual(
            [item["identity_status"] for item in linked],
            [
                "exact_name_identifier_candidate_requires_review",
                "identifier_candidate_requires_review",
                "exact_name_identifier_candidate_requires_review",
            ],
        )
        self.assertTrue(all(item["manual_review_required"] for item in linked))
        self.assertEqual(
            linked[1]["match_method"], "unique_product_type_within_exact_fund"
        )
        self.assertTrue(linked[1]["manual_review_required"])
        self.assertEqual(
            linked[2]["contemporaneous_product"]["source_rows"], [4, 5]
        )
        self.assertEqual(
            [item["current_continuity"]["status"] for item in linked],
            [
                "same_identifier_current",
                "not_in_current_register",
                "same_identifier_current",
            ],
        )

    def test_rejects_conflicting_identity_fields_for_one_pui(self):
        historical = [result_row(5, "Fund", "Product")]
        contemporaneous = [
            register_row(2, "Fund", "Product", "11111111111111"),
            register_row(3, "Other Fund", "Product", "11111111111111"),
        ]

        with self.assertRaisesRegex(ValueError, "conflicting identity fields"):
            link_apra_2021_product_identifiers(historical, contemporaneous, [])

    def test_builds_and_validates_the_approved_80_mapping_manifest(self):
        manifest = build_apra_2021_identity_decisions(
            CONTINUITY_REPORT.read_bytes(),
            generated_at="2026-09-20T23:39:03Z",
            approved=True,
            reviewer="test reviewer",
            authorization_note="Test approval.",
        )

        validated = validate_apra_2021_identity_decisions(manifest)

        self.assertEqual(validated["decision_counts"]["accepted"], 80)
        self.assertEqual(validated["decision_counts"]["exact_name"], 74)
        self.assertEqual(validated["decision_counts"]["label_variant"], 6)
        changed = copy.deepcopy(manifest)
        changed["decisions"][0]["event_id"] = "evt-changed"
        with self.assertRaisesRegex(ValueError, "changed event target"):
            validate_apra_2021_identity_decisions(changed)

    def test_approved_manifest_builds_80_products_and_result_events(self):
        manifest = build_apra_2021_identity_decisions(
            CONTINUITY_REPORT.read_bytes(),
            generated_at="2026-09-20T23:39:03Z",
            approved=True,
            reviewer="test reviewer",
            authorization_note="Test approval.",
        )

        products = ApraTestedProducts2021Adapter(manifest).parse(
            HISTORICAL_REGISTER.read_bytes()
        )
        results = ApraProductResults2021Adapter(manifest).parse(
            HISTORICAL_RESULTS.read_bytes()
        )

        self.assertEqual(products.source_metadata["product_count"], 80)
        self.assertEqual(len(products.records), 80)
        self.assertEqual(results.source_metadata["event_count"], 80)
        self.assertEqual(results.source_metadata["pass_count"], 67)
        self.assertEqual(results.source_metadata["fail_count"], 13)
        self.assertTrue(
            all(
                record.payload["participant_external_ids"][0]["role"]
                == "tested_product"
                for record in results.records
            )
        )


if __name__ == "__main__":
    unittest.main()
