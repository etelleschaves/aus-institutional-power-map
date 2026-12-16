"""Focused offline mutation checks for the two-request successor."""
import copy
import unittest
from unittest.mock import patch
import validate_brief as check

EXAMPLE = check.read(check.ROOT / "research-contract.2026-10-04/examples/research-packet.example.json")
INVENTORY = check.read(check.ROOT / "scope-review.2026-10-03/source-inventory.proposed.json")
EVIDENCE = check.read(check.RUN / "request-response-evidence.json")
DISCOVERY = check.read(check.RUN / "delegation-discovery.json")


class BriefTests(unittest.TestCase):
    def test_actual_packet_offline(self):
        with patch("socket.socket", side_effect=AssertionError("Network forbidden")):
            result, _ = check.validate()
        self.assertEqual(result["prior_locked_files_verified"], 68)
        self.assertEqual(result["unchanged_unique_originals"], 6)
        self.assertEqual(result["new_snapshots"], 0)

    def reject_evidence(self, mutate):
        document = copy.deepcopy(EVIDENCE)
        mutate(document)
        with self.assertRaises(ValueError):
            check.check_evidence(document, EXAMPLE)

    def test_seed_hash_and_holds(self):
        for index in (0, 1):
            with self.subTest(record=index, field="seed_hash"):
                self.reject_evidence(lambda d: d["records"][index].update(seed_record_sha256="0" * 64))
            with self.subTest(record=index, field="holds"):
                self.reject_evidence(lambda d: d["records"][index].update(remaining_holds=[]))

    def test_reject_causation_adoption_and_promotion(self):
        for field in ("causation_established", "adopted_provision_verified", "original_submission_verified", "implementation_verified"):
            for index in (0, 1):
                with self.subTest(record=index, field=field):
                    self.reject_evidence(lambda d: d["records"][index].update({field: True}))
        self.reject_evidence(lambda d: d["records"][1].update(technical_analysis_independently_verified=True))
        self.reject_evidence(lambda d: d["controls"].update(import_ready=True))
        self.reject_evidence(lambda d: d["controls"].update(canonical_writes=1))
        self.reject_evidence(lambda d: d["records"][0]["anchor"].update(pdf_page=26))
        self.reject_evidence(lambda d: d["source"].update(content_sha256="0" * 64))

    def test_sunlight_wording(self):
        for field, value in (("request_area_percent", 100), ("ppa_first_row_area_percent_explicit", 50), ("lpma_reported_analysis_area_percent", None), ("adopted_guide_area_percent_verified", 50), ("omission_proves_weaker_rule", True)):
            with self.subTest(field=field):
                self.reject_evidence(lambda d: d["records"][1]["source_wording_distinction"].update({field: value}))

    def test_discovery_boundaries_and_alias(self):
        mutations = [
            lambda d: d["controls"].update(authority_chain_verified=True),
            lambda d: d["controls"].update(scope_additions_approved=True),
            lambda d: d["controls"].update(contacts_made=1),
            lambda d: d["controls"].update(source_snapshots_created=1),
            lambda d: d["controls"].update(permanent_source_pdf_copies_created=1),
            lambda d: d["controls"].update(inventory_mutations=1),
            lambda d: d["verified_sources"][2].update(scope_status="approved"),
            lambda d: d["verified_sources"][2].update(existing_inventory_ids=["W12"]),
            lambda d: d["verified_sources"][2]["access"].update(sha256_inspection_only="0" * 64),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                document = copy.deepcopy(DISCOVERY)
                mutate(document)
                with self.assertRaises(ValueError):
                    check.check_discovery(document, EXAMPLE, INVENTORY)

    def test_unsent_draft_urls_and_authority(self):
        text = (check.RUN / "Permission_enquiries.DRAFT.md").read_text()
        for key in ("W75", "X01"):
            with self.subTest(document=key):
                url = next(r["url"] for r in INVENTORY["records"] if r["id"] == key)
                with self.assertRaises(ValueError):
                    check.check_drafts(text.replace(url, "https://example.invalid"), INVENTORY)
        with self.assertRaises(ValueError):
            check.check_drafts(text.replace("Unsent drafts", "Sent enquiries"), INVENTORY)
        authority = check.read(check.RUN / "work-authority.json")
        authority["boundaries"]["external_messages"] = True
        with self.assertRaises(ValueError):
            check.check_authority(authority)

    def test_lock_population_boundaries(self):
        lock = {"parent_packet_sha256": check.PARENT_HASH, "canonical_writes": 0, "independent_human_signoff": False, "files": []}
        for paths in ([], ["../../outside.json"], ["README.md", "README.md"]):
            with self.subTest(paths=paths):
                lock["files"] = [{"path": path, "sha256": "0" * 64} for path in paths]
                with patch.object(check, "read", return_value=lock):
                    with self.assertRaises(ValueError):
                        check.check_lock(check.RUN / "packet-lock.json")


if __name__ == "__main__":
    unittest.main(verbosity=2)
