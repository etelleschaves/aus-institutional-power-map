import hashlib
import json
import unittest
from decimal import Decimal
from pathlib import Path

from power_map.db import canonical_json
from power_map.ids import derived_event_id, entity_id_from_external, relationship_id


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REVIEW_DIR = PROJECT_ROOT / "power-map/08-procurement-consulting/review"
OUTPUT_DIR = REVIEW_DIR / "outputs/austender-approved-manifest"
MANIFEST_PATH = OUTPUT_DIR / "austender-procurement-manifest.review-ready.2026-09-25.json"
EXCLUSION_PATH = OUTPUT_DIR / "austender-procurement-exclusions.2026-09-25.json"
VALIDATION_PATH = OUTPUT_DIR / "austender-procurement-dry-run-validation.2026-09-25.json"
LOCK_PATH = OUTPUT_DIR / "austender-procurement-package-lock.2026-09-25.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_record(record) -> str:
    return hashlib.sha256(canonical_json(record).encode("utf-8")).hexdigest()


class AustenderManifestArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = load_json(MANIFEST_PATH)
        cls.exclusion = load_json(EXCLUSION_PATH)
        cls.validation = load_json(VALIDATION_PATH)
        cls.package_lock = load_json(LOCK_PATH)
        cls.decisions = load_json(
            REVIEW_DIR / "austender-identity-adjudication-research.2026-09-25.json"
        )
        cls.contracts = load_json(
            REVIEW_DIR / "austender-contract-proposals.2026-09-21.json"
        )

    def test_review_boundary_and_expected_population(self):
        self.assertEqual(self.manifest["status"], "review_ready")
        self.assertIsNone(self.manifest["approval"])
        self.assertEqual(
            self.manifest["decision_set_acceptance"]["status"],
            "accepted_for_manifest_preparation",
        )
        self.assertFalse(
            self.manifest["decision_set_acceptance"]["canonical_write_authorised"]
        )
        self.assertFalse(self.manifest["controls"]["canonical_write_authorised"])
        self.assertTrue(self.manifest["controls"]["apply_requires_explicit_confirmation"])
        self.assertFalse(self.manifest["controls"]["mcp_deployment_authorised"])
        self.assertEqual(
            self.manifest["counts"],
            {
                "identity_actions": 320,
                "identity_create": 319,
                "identity_match": 1,
                "excluded_identities": 1,
                "event_create": 1023,
                "excluded_events": 5,
                "relationship_create": 1019,
                "relationship_source_proposals": 1023,
                "relationship_consolidations": 4,
                "excluded_relationships": 5,
                "evidence_source_create": 220,
                "existing_evidence_anchor_create": 1125,
                "evidence_anchor_create_total": 1345,
                "record_evidence_link_create": 4414,
                "ingest_run_create": 1,
                "source_record_create": 2377,
                "identity_resolution_create": 320,
                "open_review_item_create": 11,
            },
        )

    def test_complete_identity_event_and_relationship_accounting(self):
        all_identity_keys = {
            item["source_external_key"] for item in self.decisions["decisions"]
        }
        eligible_identity_keys = {
            item["source_external_key"] for item in self.manifest["identity_actions"]
        }
        held_identity_keys = {
            item["source_external_key"] for item in self.exclusion["held_identities"]
        }
        self.assertEqual(all_identity_keys, eligible_identity_keys | held_identity_keys)
        self.assertFalse(eligible_identity_keys & held_identity_keys)
        self.assertEqual(held_identity_keys, {"agency:national environmental protection agency"})

        all_event_keys = {
            item["event"]["source_external_key"] for item in self.contracts["proposals"]
        }
        eligible_event_keys = {
            item["source_external_key"] for item in self.manifest["event_actions"]
        }
        excluded_event_keys = {
            item["event_source_external_key"]
            for item in self.exclusion["excluded_contracts"]
        }
        self.assertEqual(all_event_keys, eligible_event_keys | excluded_event_keys)
        self.assertFalse(eligible_event_keys & excluded_event_keys)

        all_relationship_keys = {
            item["relationship"]["source_external_key"]
            for item in self.contracts["proposals"]
        }
        eligible_relationship_keys = {
            key
            for item in self.manifest["relationship_actions"]
            for key in item["source_external_keys"]
        }
        excluded_relationship_keys = {
            item["relationship_source_external_key"]
            for item in self.exclusion["excluded_contracts"]
        }
        self.assertEqual(
            all_relationship_keys,
            eligible_relationship_keys | excluded_relationship_keys,
        )
        self.assertFalse(eligible_relationship_keys & excluded_relationship_keys)

        unmatched = {
            item["source_record_id"]
            for item in self.manifest["source_record_actions"]
            if item["resolution_status"] == "unmatched"
        }
        queued = {
            item["source_record_id"] for item in self.manifest["review_queue_actions"]
        }
        self.assertEqual(unmatched, queued)
        self.assertEqual(len(unmatched), 11)
        self.assertEqual(
            self.manifest["ingest_run_action"]["counts"]["by_resolution_status"],
            {"created": 2361, "matched": 5, "unmatched": 11},
        )

    def test_ids_payloads_and_package_files_are_hash_locked(self):
        for group_name in (
            "evidence_source_actions",
            "identity_actions",
            "event_actions",
            "relationship_actions",
        ):
            for action in self.manifest[group_name]:
                if action["record"] is None:
                    self.assertIsNone(action["expected_record_sha256"])
                else:
                    self.assertEqual(
                        action["expected_record_sha256"],
                        sha256_record(action["record"]),
                    )
        for action in self.manifest["existing_evidence_anchor_actions"]:
            self.assertEqual(
                action["expected_anchor_sha256"],
                sha256_record(action["anchor"]),
            )

        anchor_support = set()
        for action in self.manifest["evidence_source_actions"]:
            for anchor in action["record"]["anchors"]:
                for record_id in anchor["supports_record_ids"]:
                    anchor_support.add(
                        (
                            {"ent": "entity", "evt": "event", "rel": "relationship"}[
                                record_id.split("-", 1)[0]
                            ],
                            record_id,
                            action["source_id"],
                            anchor["anchor_id"],
                        )
                    )
        for action in self.manifest["existing_evidence_anchor_actions"]:
            anchor = action["anchor"]
            for record_id in anchor["supports_record_ids"]:
                anchor_support.add(
                    (
                        {"ent": "entity", "evt": "event", "rel": "relationship"}[
                            record_id.split("-", 1)[0]
                        ],
                        record_id,
                        action["evidence_source_id"],
                        anchor["anchor_id"],
                    )
                )
        explicit_links = {
            (
                item["record_kind"],
                item["record_id"],
                item["evidence_source_id"],
                item["anchor_id"],
            )
            for item in self.manifest["record_evidence_actions"]
        }
        self.assertEqual(explicit_links, anchor_support)

        for item in self.manifest["identity_actions"]:
            if item["action"] != "create":
                continue
            external = item["record"]["external_ids"]
            self.assertEqual(len(external), 1)
            self.assertEqual(
                item["target_entity_id"],
                entity_id_from_external(external[0]["system"], external[0]["value"]),
            )
        for item in self.manifest["event_actions"]:
            self.assertEqual(
                item["event_id"],
                derived_event_id("austender_cn", item["record"]["attributes"]["CN_ID"]),
            )
        for item in self.manifest["relationship_actions"]:
            record = item["record"]
            self.assertEqual(
                item["relationship_id"],
                relationship_id(
                    record["subject_id"],
                    record["predicate"],
                    record["object_id"],
                    record["valid_from"],
                    record["valid_to"],
                ),
            )

        for file_lock in self.package_lock["files"]:
            path = PROJECT_ROOT / file_lock["path"]
            self.assertTrue(path.is_file())
            self.assertEqual(file_lock["sha256"], sha256_file(path))

    def test_relationship_consolidation_preserves_each_contract(self):
        event_by_id = {
            item["event_id"]: item["record"] for item in self.manifest["event_actions"]
        }
        consolidations = []
        for item in self.manifest["relationship_actions"]:
            record = item["record"]
            basis_events = [event_by_id[event_id] for event_id in record["basis_event_ids"]]
            cn_ids = sorted(event["attributes"]["CN_ID"] for event in basis_events)
            self.assertEqual(cn_ids, sorted(record["qualifiers"]["CN_IDs"]))
            self.assertEqual(
                cn_ids,
                sorted(contract["CN_ID"] for contract in record["qualifiers"]["contracts"]),
            )
            self.assertEqual(
                item["source_external_keys"],
                sorted(f"procures:{cn_id}" for cn_id in cn_ids),
            )
            self.assertEqual(
                Decimal(record["qualifiers"]["reported_value_aud_total"]),
                sum(
                    Decimal(event["attributes"]["reported_value_aud"])
                    for event in basis_events
                ),
            )
            if len(basis_events) > 1:
                consolidations.append(cn_ids)
        self.assertEqual(
            sorted(consolidations),
            sorted(
                [
                    ["CN4211915", "CN4211917"],
                    ["CN4226872", "CN4226878"],
                    ["CN4230040", "CN4232341"],
                    ["CN4251526", "CN4251527"],
                ]
            ),
        )

    def test_temporal_name_and_collision_decisions(self):
        by_source_key = {
            item["source_external_key"]: item for item in self.manifest["identity_actions"]
        }
        thinkplace = by_source_key["supplier:abn:28673168244"]["record"]
        self.assertEqual(
            thinkplace["canonical_name"],
            "SYNERGY GROUP AUSTRALIA QUEENSLAND PTY LTD",
        )
        former = [
            item
            for item in thinkplace["aliases"]
            if item["alias_type"] == "former_name"
            and item["name"].casefold() == "thinkplace australia pty ltd"
        ]
        self.assertEqual(
            [(item["valid_from"], item["valid_to"]) for item in former],
            [("2024-05-18", "2026-08-21")],
        )
        synergy_ids = {
            by_source_key[f"supplier:abn:{abn}"]["target_entity_id"]
            for abn in ("65119369827", "86693296632")
        }
        self.assertEqual(len(synergy_ids), 2)

    def test_validation_passed_in_read_only_mode_and_database_did_not_change(self):
        self.assertEqual(self.validation["status"], "pass")
        self.assertFalse(self.validation["canonical_write_performed"])
        self.assertEqual(self.validation["failures"], [])
        self.assertEqual(
            self.validation["database_state_before"],
            self.validation["database_state_after"],
        )
        checks = {item["name"]: item["status"] for item in self.validation["checks"]}
        self.assertEqual(len(checks), 27)
        self.assertTrue(all(status == "pass" for status in checks.values()))
        self.assertEqual(checks["database_transaction_read_only"], "pass")
        self.assertEqual(checks["canonical_database_unchanged"], "pass")


if __name__ == "__main__":
    unittest.main()
