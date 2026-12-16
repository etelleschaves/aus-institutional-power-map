import unittest

from power_map.ids import (
    entity_id_from_external,
    normalize_external_id,
    normalize_name,
    source_record_id,
    stable_id,
)


class IdentifierTests(unittest.TestCase):
    def test_stable_ids_are_deterministic_and_namespaced(self):
        first = stable_id("ent", "apra", "R1001693")
        second = stable_id("ent", "apra", "R1001693")
        different = stable_id("ent", "apra", "R1004489")
        self.assertEqual(first, second)
        self.assertNotEqual(first, different)
        self.assertRegex(first, r"^ent-[a-f0-9]{32}$")

    def test_external_identifier_normalization_is_conservative(self):
        self.assertEqual(normalize_external_id("ABN", "65 714 394 898"), "65714394898")
        self.assertEqual(normalize_external_id("apra_rse_registration", " r1001693 "), "R1001693")
        self.assertEqual(
            normalize_external_id("apra_product_unique_identifier", " 65714 394898856 "),
            "65714394898856",
        )
        self.assertEqual(normalize_name("  Australian—Super  "), "australian super")

    def test_canonical_id_uses_external_authority_not_display_name(self):
        self.assertEqual(
            entity_id_from_external("apra_rse_registration", "R1001693"),
            entity_id_from_external("apra_rse_registration", " r1001693 "),
        )

    def test_source_record_identity_includes_adapter_version(self):
        old = source_record_id("apra", "0.1.0", "snap-a", "R1001693", "entity")
        new = source_record_id("apra", "0.2.0", "snap-a", "R1001693", "entity")
        self.assertNotEqual(old, new)


if __name__ == "__main__":
    unittest.main()
