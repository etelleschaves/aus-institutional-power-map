"""Offline mutation tests for the bounded authority-gap supplement."""
import copy
import unittest
import validate_checkpoint as check

SOURCE = check.read(check.RUN / "model-supplement.json")
INVENTORY = check.read(check.ROOT / "scope-review.2026-10-03/source-inventory.proposed.json")
EXAMPLE = check.read(check.ROOT / "research-contract.2026-10-04/examples/research-packet.example.json")
SEED = next(r for r in EXAMPLE["records"] if r["seed_record_key"] == "T02")


class CheckpointTests(unittest.TestCase):
    def test_actual_packet(self):
        result, _ = check.validate()
        self.assertEqual(result["prior_locked_files_verified"], 58)
        self.assertEqual(result["new_snapshots"], 0)

    def test_valid_partial_supplement(self):
        check.check_supplement(SOURCE, SEED, INVENTORY)

    def test_reject_boundary_mutations(self):
        mutations = [
            lambda d: d.update(parent_packet_sha256="0" * 64),
            lambda d: d["controls"].update(import_ready=True),
            lambda d: d["controls"].update(new_source_snapshots=1),
            lambda d: d["deltas"].append(copy.deepcopy(d["deltas"][0])),
            lambda d: d["deltas"][0].update(seed_record_sha256="0" * 64),
            lambda d: d["deltas"][0].update(grant_instrument_verified=True),
            lambda d: d["deltas"][0].update(remaining_holds=[]),
            lambda d: d["deltas"][0]["remaining_holds"].remove("identity_review"),
            lambda d: d["deltas"][0]["listed_attachment"].update(source_is_listed_instrument=True),
            lambda d: d["deltas"][0]["listed_attachment"].update(instrument_date="2021-03-16"),
            lambda d: d["deltas"][0]["anchor"].update(content_sha256="0" * 64),
            lambda d: d["deltas"][0]["anchor"].update(pdf_page=7),
            lambda d: d["deltas"][0]["inventory_reconciliation"].update(all_unretained_document_contents_searched=True),
            lambda d: d["deltas"][0]["inventory_reconciliation"].update(retained_grant_instrument_identified=True),
        ]
        for i, mutate in enumerate(mutations):
            with self.subTest(mutation=i):
                document = copy.deepcopy(SOURCE)
                mutate(document)
                with self.assertRaises(ValueError):
                    check.check_supplement(document, SEED, INVENTORY)


if __name__ == "__main__":
    unittest.main(verbosity=2)
