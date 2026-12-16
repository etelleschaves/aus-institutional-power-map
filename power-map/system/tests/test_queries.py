import tempfile
import unittest
from pathlib import Path

from power_map.db import initialize
from power_map.queries import (
    compare_actor_positions,
    get_actor_positions,
    get_entity_profile,
    get_reform_components,
    list_reforms,
    search_entities,
    trace_claim_evidence,
)


TIMESTAMP = "2026-09-17T12:00:00Z"
REFORM_ID = "ent-query-reform"
ACTOR_A_ID = "ent-query-actor-a"
ACTOR_B_ID = "ent-query-actor-b"
CLAIM_A_ONE = "clm-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"


def seed_query_fixture(connection):
    connection.execute(
        """
        INSERT INTO evidence_sources(
            evidence_source_id, catalog_source_id, source_type, authority_tier,
            publisher, title, canonical_url, published_at, retrieved_at,
            snapshot_status, content_hash, archived_location, jurisdictions,
            review_status, created_at, updated_at, notes
        ) VALUES (?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "src-query-submission",
            "policy_submission",
            1,
            "Actor A",
            "Submission on the National Integrity Reform",
            "https://example.test/submission.pdf",
            "2026-03-01",
            TIMESTAMP,
            "archived",
            "a" * 64,
            "raw/query/submission.pdf",
            connection.json(["AU"]),
            "verified",
            TIMESTAMP,
            TIMESTAMP,
            None,
        ),
    )
    for anchor_id, locator, paraphrase, extracted_text in (
        (
            "anc-query-page-4",
            "page 4",
            "Defines the reform components and supports transparency.",
            "Actor A supports public reporting because it improves transparency and accountability.",
        ),
        (
            "anc-query-page-5",
            "page 5",
            "Discusses enforcement settings.",
            "The submission discusses the enforcement threshold and procedural safeguards.",
        ),
    ):
        connection.execute(
            """
            INSERT INTO evidence_anchors(
                anchor_id, evidence_source_id, anchor_type, locator, paraphrase,
                verbatim_quote, created_at, extracted_text
            ) VALUES (?, ?, ?, ?, ?, NULL, ?, ?)
            """,
            (
                anchor_id,
                "src-query-submission",
                "page",
                locator,
                paraphrase,
                TIMESTAMP,
                extracted_text,
            ),
        )

    entities = (
        (
            REFORM_ID,
            "reform",
            ["legislative_reform"],
            "National Integrity Reform",
            "Cross-sector reform used to test the query contract.",
            ["integrity", "test-fixture"],
        ),
        (
            ACTOR_A_ID,
            "organisation",
            ["civil_society"],
            "Australian Transparency Council",
            "A civil-society organisation.",
            ["integrity"],
        ),
        (
            ACTOR_B_ID,
            "office",
            ["statutory_office"],
            "National Integrity Commissioner",
            "A statutory office.",
            ["integrity"],
        ),
    )
    for entity_id, entity_type, subtypes, name, description, tags in entities:
        connection.execute(
            """
            INSERT INTO entities(
                entity_id, entity_type, entity_subtypes, canonical_name,
                description, jurisdictions, tags, status, valid_from, valid_to,
                review_status, confidence, created_at, updated_at, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 'current', ?, NULL, 'verified',
                      'high', ?, ?, NULL)
            """,
            (
                entity_id,
                entity_type,
                connection.json(subtypes),
                name,
                description,
                connection.json(["AU"]),
                connection.json(tags),
                "2026-01-01",
                TIMESTAMP,
                TIMESTAMP,
            ),
        )
    connection.execute(
        """
        INSERT INTO entity_aliases(
            alias_id, entity_id, name, normalized_name, alias_type,
            valid_from, valid_to, created_at
        ) VALUES (?, ?, ?, ?, ?, NULL, NULL, ?)
        """,
        (
            "als-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            ACTOR_A_ID,
            "ATC",
            "atc",
            "abbreviation",
            TIMESTAMP,
        ),
    )
    connection.execute(
        """
        INSERT INTO external_identifiers(
            external_identifier_id, entity_id, system, value,
            normalized_value, valid_from, valid_to, created_at
        ) VALUES (?, ?, ?, ?, ?, NULL, NULL, ?)
        """,
        (
            "xid-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            ACTOR_A_ID,
            "ABN",
            "12 345 678 901",
            "12345678901",
            TIMESTAMP,
        ),
    )

    connection.execute(
        """
        INSERT INTO events(
            event_id, event_type, name, description, event_date, event_end_date,
            date_precision, decision_stage, jurisdictions, outcome_status,
            review_status, confidence, created_at, updated_at, notes, attributes
        ) VALUES (?, ?, ?, ?, ?, NULL, 'day', 'consultation', ?, 'completed',
                  'verified', 'high', ?, ?, NULL, ?)
        """,
        (
            "evt-query-submission",
            "submission",
            "Actor submissions on integrity reform",
            "Public consultation submissions.",
            "2026-03-01",
            connection.json(["AU"]),
            TIMESTAMP,
            TIMESTAMP,
            connection.json({"consultation": "integrity-reform"}),
        ),
    )
    for actor_id in (ACTOR_A_ID, ACTOR_B_ID):
        connection.execute(
            "INSERT INTO event_participants(event_id, entity_id, role) VALUES (?, ?, ?)",
            ("evt-query-submission", actor_id, "submitter"),
        )
    connection.execute(
        "INSERT INTO event_reforms(event_id, reform_id) VALUES (?, ?)",
        ("evt-query-submission", REFORM_ID),
    )
    connection.execute(
        """
        INSERT INTO relationships(
            relationship_id, subject_id, predicate, object_id, valid_from,
            valid_to, recorded_at, superseded_at, jurisdictions, reform_id,
            assertion_type, review_status, confidence, resistance_channels,
            decision_stages, qualifiers, derivation_rule, input_record_ids,
            hypothesis_text, falsification_condition, alternative_explanations,
            created_at, updated_at, notes
        ) VALUES (?, ?, 'SUPPORTS_REFORM', ?, ?, ?, ?, NULL, ?, ?, 'declared',
                  'verified', 'high', ?, ?, ?, NULL, ?, NULL, NULL, ?, ?, ?, NULL)
        """,
        (
            "rel-query-actor-a-reform",
            ACTOR_A_ID,
            REFORM_ID,
            "2026-03-01",
            "2026-06-30",
            TIMESTAMP,
            connection.json(["AU"]),
            REFORM_ID,
            connection.json(["public_advocacy"]),
            connection.json(["consultation"]),
            connection.json({"scope": "public reporting"}),
            connection.json([]),
            connection.json([]),
            TIMESTAMP,
            TIMESTAMP,
        ),
    )

    components = (
        (
            "cmp-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "public-reporting",
            "Public reporting",
            1,
            "anc-query-page-4",
        ),
        (
            "cmp-bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
            "enforcement-threshold",
            "Enforcement threshold",
            2,
            "anc-query-page-5",
        ),
        (
            "cmp-cccccccccccccccccccccccccccccccc",
            "review-mechanism",
            "Review mechanism",
            3,
            "anc-query-page-5",
        ),
    )
    for component_id, key, name, sort_order, anchor_id in components:
        connection.execute(
            """
            INSERT INTO reform_components(
                component_id, reform_id, component_key, name, description,
                sort_order, status, review_status, source_anchor_id,
                created_at, updated_at, notes
            ) VALUES (?, ?, ?, ?, ?, ?, 'proposed', 'verified', ?, ?, ?, NULL)
            """,
            (
                component_id,
                REFORM_ID,
                key,
                name,
                f"Definition for {name}.",
                sort_order,
                anchor_id,
                TIMESTAMP,
                TIMESTAMP,
            ),
        )

    claims = (
        (
            CLAIM_A_ONE,
            ACTOR_A_ID,
            "cmp-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "supports",
            "Supports public reporting.",
            ["Transparency"],
            "2026-03-01",
            "anc-query-page-4",
        ),
        (
            "clm-bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
            ACTOR_B_ID,
            "cmp-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "supports",
            "Supports public reporting with statutory safeguards.",
            ["Accountability"],
            "2026-03-01",
            "anc-query-page-4",
        ),
        (
            "clm-cccccccccccccccccccccccccccccccc",
            ACTOR_A_ID,
            "cmp-bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
            "opposes",
            "Opposes the proposed enforcement threshold.",
            ["Threshold is too high"],
            "2026-03-01",
            "anc-query-page-5",
        ),
        (
            "clm-dddddddddddddddddddddddddddddddd",
            ACTOR_B_ID,
            "cmp-bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
            "conditional",
            "Supports the threshold only with procedural safeguards.",
            ["Due process"],
            "2026-03-01",
            "anc-query-page-5",
        ),
    )
    for claim_id, actor_id, component_id, stance, statement, reasons, valid_from, anchor_id in claims:
        connection.execute(
            """
            INSERT INTO claims(
                claim_id, claimant_id, reform_id, component_id,
                submission_event_id, claim_kind, stance, statement, reasons,
                valid_from, valid_to, assertion_type, review_status, confidence,
                created_at, updated_at, notes
            ) VALUES (?, ?, ?, ?, ?, 'position', ?, ?, ?, ?, NULL, 'declared',
                      'verified', 'high', ?, ?, NULL)
            """,
            (
                claim_id,
                actor_id,
                REFORM_ID,
                component_id,
                "evt-query-submission",
                stance,
                statement,
                connection.json(reasons),
                valid_from,
                TIMESTAMP,
                TIMESTAMP,
            ),
        )
        connection.execute(
            """
            INSERT INTO claim_evidence(claim_id, evidence_source_id, anchor_id)
            VALUES (?, ?, ?)
            """,
            (claim_id, "src-query-submission", anchor_id),
        )
    connection.commit()


class QueryServiceTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.connection = initialize(
            Path(self.directory.name) / "query.sqlite",
            timestamp=TIMESTAMP,
        )
        seed_query_fixture(self.connection)

    def tearDown(self):
        self.connection.close()
        self.directory.cleanup()

    def test_search_entities_resolves_alias_and_external_identifier(self):
        by_alias = search_entities(self.connection, "ATC")
        by_identifier = search_entities(self.connection, "12345678901")
        self.assertEqual(by_alias["entities"][0]["entity_id"], ACTOR_A_ID)
        self.assertEqual(by_identifier["entities"][0]["entity_id"], ACTOR_A_ID)
        self.assertEqual(by_alias["entities"][0]["aliases"][0]["name"], "ATC")

    def test_entity_profile_is_temporal_and_cross_domain(self):
        active = get_entity_profile(self.connection, ACTOR_A_ID, as_of="2026-05-01")
        expired = get_entity_profile(self.connection, ACTOR_A_ID, as_of="2026-07-01")
        self.assertEqual(active["counts"], {"relationships": 1, "events": 1, "claims": 2})
        self.assertEqual(expired["counts"]["relationships"], 0)
        self.assertEqual(active["entity"]["entity_subtypes"], ["civil_society"])

    def test_reform_listing_and_component_counts(self):
        reforms = list_reforms(self.connection)
        components = get_reform_components(self.connection, REFORM_ID)
        self.assertEqual(reforms["count"], 1)
        self.assertEqual(reforms["reforms"][0]["component_count"], 3)
        self.assertEqual(reforms["reforms"][0]["claim_count"], 4)
        self.assertEqual(components["components"][0]["stance_counts"], {"supports": 2})

    def test_positions_filter_and_decode_reasons(self):
        result = get_actor_positions(
            self.connection,
            REFORM_ID,
            actor_id=ACTOR_A_ID,
            stance="supports",
        )
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["positions"][0]["reasons"], ["Transparency"])
        self.assertEqual(result["positions"][0]["evidence_count"], 1)

    def test_compare_classifies_alignment_divergence_and_missingness(self):
        result = compare_actor_positions(
            self.connection,
            REFORM_ID,
            [ACTOR_A_ID, ACTOR_B_ID],
        )
        classifications = {
            component["component_key"]: component["classification"]
            for component in result["components"]
        }
        self.assertEqual(
            classifications,
            {
                "public-reporting": "aligned",
                "enforcement-threshold": "divergent",
                "review-mechanism": "unrecorded",
            },
        )
        self.assertIn("not evidence of coordination", result["controls"]["comparison"])

    def test_trace_claim_evidence_preserves_locator_and_source(self):
        result = trace_claim_evidence(self.connection, CLAIM_A_ONE)
        evidence = result["evidence"][0]
        self.assertEqual(evidence["locator"], "page 4")
        self.assertEqual(evidence["source_link"], "https://example.test/submission.pdf#page=4")
        self.assertNotIn("extracted_text", evidence)
        self.assertIn("text_excerpt", evidence)

    def test_validation_rejects_unbounded_or_ambiguous_requests(self):
        with self.assertRaisesRegex(ValueError, "ISO date"):
            get_entity_profile(self.connection, ACTOR_A_ID, as_of="September 2026")
        with self.assertRaisesRegex(ValueError, "between 2 and 20"):
            compare_actor_positions(self.connection, REFORM_ID, [ACTOR_A_ID])
        with self.assertRaisesRegex(ValueError, "stance must be"):
            get_actor_positions(self.connection, REFORM_ID, stance="enthusiastic")


if __name__ == "__main__":
    unittest.main()
