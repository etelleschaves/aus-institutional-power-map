import json
import unittest

from jsonschema import Draft202012Validator, FormatChecker

from power_map.db import POWER_MAP_ROOT


class ProcurementPilotScopeTests(unittest.TestCase):
    def test_scope_validates_and_retains_interpretation_boundaries(self):
        schema = json.loads(
            (
                POWER_MAP_ROOT
                / "01-ontology"
                / "schemas"
                / "procurement_pilot_scope.schema.v0.1.0.json"
            ).read_text(encoding="utf-8")
        )
        scope = json.loads(
            (
                POWER_MAP_ROOT
                / "08-procurement-consulting"
                / "procurement-consulting-pilot-scope.v0.1.0.json"
            ).read_text(encoding="utf-8")
        )
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(scope)
        self.assertEqual(scope["source"]["standing_offer_notice_id"], "SON3751667")
        self.assertEqual(
            scope["canonical_mapping"]["relationships"][0]["predicate"],
            "PROCURES_FROM",
        )
        controls = " ".join(scope["interpretation_controls"]).casefold()
        self.assertIn("does not establish lobbying", controls)
        self.assertIn("not actual expenditure", controls)


if __name__ == "__main__":
    unittest.main()
