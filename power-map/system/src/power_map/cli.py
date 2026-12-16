"""Command-line interface for Phase 1 data operations."""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from .apra_governance_report import write_apra_governance_report
from .apra_2021_crosswalk import (
    write_apra_2021_identifier_continuity,
    write_apra_2021_product_crosswalk,
)
from .apra_2021_product_results import write_apra_2021_identity_decisions
from .apra_mysuper_report import write_apra_mysuper_report
from .apra_report import write_apra_review_report
from .austender_report import write_austender_review_packages
from .claim_positions import load_component_manifest, load_reform_components
from .claim_corrections import (
    apply_claim_correction,
    build_claim_correction_manifest,
    load_correction_manifest,
    validate_claim_correction_manifest,
)
from .corpus_qa import audit_reform_corpus, write_corpus_qa
from .db import DatabaseTarget, connect, decode_json, initialize
from .double_coding import validate_blind_double_coding_packet
from .export import write_exports
from .evidence import search_evidence_anchors
from .fixture_loader import load_fixture
from .lineage import write_historical_product_lineage_register
from .obsidian_export import build_obsidian_export
from .phase2_exit import audit_phase2_exit, write_phase2_exit_audit
from .procurement_analytics import (
    build_procurement_reconciliation,
    write_procurement_reconciliation,
)
from .queries import (
    compare_actor_positions,
    get_actor_positions,
    get_entity_profile,
    get_historical_product_outcome,
    get_procurement_contract,
    get_reform_components,
    list_historical_product_outcomes,
    list_procurement_contracts,
    list_reforms,
    search_entities,
    trace_claim_evidence,
)
from .read_models import (
    build_historical_product_outcomes_model,
    build_procurement_landscape_model,
    build_reform_position_explorer_model,
)
from .review import (
    accept_entity_create,
    accept_entity_match,
    reject_review_item,
    supersede_review_items,
)
from .review_batch import (
    apply_review_batch,
    build_apra_licensee_review_batch,
    build_apra_product_offer_review_batch,
    build_apra_product_review_batch,
    build_apra_relationship_review_batch,
    build_apra_review_batch,
    build_source_entity_review_batch,
    build_source_event_review_batch,
    build_source_claim_review_batch,
    build_source_relationship_review_batch,
)
from .submission_batch import validate_submission_batch_manifest
from .submission_coverage import (
    build_submission_import_queue,
    validate_submission_coverage_register,
)
from .workflow import (
    PHASE0_FIXTURE,
    TREASURY_URL,
    build_demo,
    capture_austender_report_file,
    capture_apra_mysuper_register_2021_file,
    ingest_apra_governance_file,
    ingest_apra_file,
    ingest_apra_mysuper_file,
    ingest_apra_performance_results_2021_file,
    ingest_apra_product_results_2021_file,
    ingest_apra_tested_products_2021_file,
    ingest_policy_document_file,
    ingest_treasury_capture_file,
    ingest_treasury_file,
    load_apra_scope,
    prepare_apra_scope,
)


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def add_database_arguments(command: argparse.ArgumentParser) -> None:
    group = command.add_mutually_exclusive_group()
    group.add_argument("--db", type=Path, help="SQLite verification database path")
    group.add_argument(
        "--database-url",
        help="PostgreSQL URL; prefer the POWER_MAP_DATABASE_URL environment variable when it contains credentials",
    )
    command.add_argument(
        "--schema",
        help="Optional PostgreSQL schema; defaults to POWER_MAP_DATABASE_SCHEMA or the connection search path",
    )


def database_options(args: Any) -> tuple[DatabaseTarget, Optional[str]]:
    if args.database_url:
        target: DatabaseTarget = args.database_url
    elif args.db:
        target = args.db
    else:
        configured = os.environ.get("POWER_MAP_DATABASE_URL")
        if not configured:
            raise SystemExit(
                "Provide --db, --database-url, or the POWER_MAP_DATABASE_URL environment variable"
            )
        target = configured
    schema = args.schema or os.environ.get("POWER_MAP_DATABASE_SCHEMA")
    return target, schema


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(
        prog="power-map", description="MAW-AUS canonical ingest, review, query, and export tools"
    )
    sub = command.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init-db", help="Create, migrate, and seed a database")
    add_database_arguments(init)
    init.add_argument("--timestamp", default=None)
    init.add_argument("--load-phase0", action="store_true")

    apra = sub.add_parser("ingest-apra", help="Capture and ingest an APRA RSE XML or ZIP")
    add_database_arguments(apra)
    apra.add_argument("--source", type=Path, required=True)
    apra.add_argument("--data-root", type=Path, required=True)
    apra.add_argument("--scope", type=Path, help="Validated APRA MySuper scope manifest")
    apra.add_argument("--retrieved-at", default=None)

    governance = sub.add_parser(
        "ingest-apra-governance",
        help="Ingest scoped RSE licensees and trustee responsibility relationships",
    )
    add_database_arguments(governance)
    governance.add_argument("--source", type=Path, required=True)
    governance.add_argument("--scope", type=Path, required=True)
    governance.add_argument("--data-root", type=Path, required=True)
    governance.add_argument("--retrieved-at", default=None)

    mysuper = sub.add_parser(
        "ingest-apra-mysuper-products",
        help="Ingest scoped MySuper product entities and RSE offer relationships",
    )
    add_database_arguments(mysuper)
    mysuper.add_argument("--source", type=Path, required=True)
    mysuper.add_argument("--scope", type=Path, required=True)
    mysuper.add_argument("--data-root", type=Path, required=True)
    mysuper.add_argument("--retrieved-at", default=None)

    scope = sub.add_parser(
        "prepare-apra-scope",
        help="Capture the APRA workbook and build the current MySuper RSE scope",
    )
    add_database_arguments(scope)
    scope.add_argument("--source", type=Path, required=True)
    scope.add_argument("--output", type=Path, required=True)
    scope.add_argument("--data-root", type=Path, required=True)
    scope.add_argument("--extract-date", required=True)
    scope.add_argument("--retrieved-at", default=None)

    report = sub.add_parser(
        "apra-report",
        help="Write the duplicate, alias and unmatched report for a scoped APRA ingest",
    )
    add_database_arguments(report)
    report.add_argument("--scope", type=Path, required=True)
    report.add_argument("--output", type=Path, required=True)
    report.add_argument("--generated-at", default=None)
    report.add_argument("--filename-prefix", default="apra-pilot-ingest-report")

    batch_build = sub.add_parser(
        "apra-review-batch-build",
        help="Build a complete manifest of APRA identity-review decisions",
    )
    add_database_arguments(batch_build)
    batch_build.add_argument("--scope", type=Path, required=True)
    batch_build.add_argument("--output", type=Path, required=True)
    batch_build.add_argument("--generated-at", default=None)
    batch_build.add_argument("--approve", action="store_true")
    batch_build.add_argument("--reviewer")
    batch_build.add_argument("--authorization-note")

    licensee_batch = sub.add_parser(
        "apra-licensee-review-batch-build",
        help="Build a complete APRA RSE-licensee identity-decision manifest",
    )
    add_database_arguments(licensee_batch)
    licensee_batch.add_argument("--scope", type=Path, required=True)
    licensee_batch.add_argument("--output", type=Path, required=True)
    licensee_batch.add_argument("--generated-at", default=None)
    licensee_batch.add_argument("--approve", action="store_true")
    licensee_batch.add_argument("--reviewer")
    licensee_batch.add_argument("--authorization-note")

    relationship_batch = sub.add_parser(
        "apra-relationship-review-batch-build",
        help="Build APRA trustee-to-RSE relationship decisions after licensee resolution",
    )
    add_database_arguments(relationship_batch)
    relationship_batch.add_argument("--scope", type=Path, required=True)
    relationship_batch.add_argument("--output", type=Path, required=True)
    relationship_batch.add_argument("--generated-at", default=None)
    relationship_batch.add_argument("--approve", action="store_true")
    relationship_batch.add_argument("--reviewer")
    relationship_batch.add_argument("--authorization-note")

    product_batch = sub.add_parser(
        "apra-product-review-batch-build",
        help="Build a complete APRA MySuper product identity-decision manifest",
    )
    add_database_arguments(product_batch)
    product_batch.add_argument("--scope", type=Path, required=True)
    product_batch.add_argument("--output", type=Path, required=True)
    product_batch.add_argument("--generated-at", default=None)
    product_batch.add_argument("--approve", action="store_true")
    product_batch.add_argument("--reviewer")
    product_batch.add_argument("--authorization-note")

    product_offer_batch = sub.add_parser(
        "apra-product-offer-review-batch-build",
        help="Build APRA RSE-to-MySuper-product OFFERS decisions after product resolution",
    )
    add_database_arguments(product_offer_batch)
    product_offer_batch.add_argument("--scope", type=Path, required=True)
    product_offer_batch.add_argument("--output", type=Path, required=True)
    product_offer_batch.add_argument("--generated-at", default=None)
    product_offer_batch.add_argument("--approve", action="store_true")
    product_offer_batch.add_argument("--reviewer")
    product_offer_batch.add_argument("--authorization-note")

    governance_report = sub.add_parser(
        "apra-governance-report",
        help="Write APRA RSE-licensee and trustee-responsibility coverage",
    )
    add_database_arguments(governance_report)
    governance_report.add_argument("--scope", type=Path, required=True)
    governance_report.add_argument("--output", type=Path, required=True)
    governance_report.add_argument("--generated-at", default=None)

    mysuper_report = sub.add_parser(
        "apra-mysuper-report",
        help="Write APRA MySuper product and RSE-offer coverage",
    )
    add_database_arguments(mysuper_report)
    mysuper_report.add_argument("--scope", type=Path, required=True)
    mysuper_report.add_argument("--output", type=Path, required=True)
    mysuper_report.add_argument("--generated-at", default=None)

    batch_apply = sub.add_parser(
        "review-batch-apply",
        help="Validate and atomically apply an approved identity or relationship manifest",
    )
    add_database_arguments(batch_apply)
    batch_apply.add_argument("--manifest", type=Path, required=True)
    batch_apply.add_argument("--receipt", type=Path, required=True)
    batch_apply.add_argument("--applied-at", default=None)
    batch_apply.add_argument("--confirm-approved", action="store_true")

    treasury = sub.add_parser("ingest-treasury", help="Capture and ingest a Treasury consultation page")
    add_database_arguments(treasury)
    treasury.add_argument("--source", type=Path, required=True)
    treasury.add_argument("--url", default=TREASURY_URL)
    treasury.add_argument("--data-root", type=Path, required=True)
    treasury.add_argument("--retrieved-at", default=None)

    policy = sub.add_parser(
        "ingest-policy-document",
        help="Capture and ingest a manifest-anchored official policy PDF",
    )
    add_database_arguments(policy)
    policy.add_argument("--source", type=Path, required=True)
    policy.add_argument("--package", type=Path, required=True)
    policy.add_argument("--data-root", type=Path, required=True)
    policy.add_argument("--retrieved-at", default=None)

    components = sub.add_parser(
        "reform-components-load",
        help="Load an approved reform-component manifest",
    )
    add_database_arguments(components)
    components.add_argument("--manifest", type=Path, required=True)
    components.add_argument("--loaded-at", default=None)

    treasury_capture = sub.add_parser(
        "ingest-treasury-capture",
        help="Capture and ingest a structured rendered-page capture",
    )
    add_database_arguments(treasury_capture)
    treasury_capture.add_argument("--source", type=Path, required=True)
    treasury_capture.add_argument("--data-root", type=Path, required=True)
    treasury_capture.add_argument("--retrieved-at", default=None)

    apra_results = sub.add_parser(
        "ingest-apra-performance-results-2021",
        help="Capture and ingest APRA's product-level 2021 result workbook",
    )
    add_database_arguments(apra_results)
    apra_results.add_argument("--source", type=Path, required=True)
    apra_results.add_argument("--data-root", type=Path, required=True)
    apra_results.add_argument("--retrieved-at", default=None)

    historical_register = sub.add_parser(
        "capture-apra-mysuper-register-2021",
        help="Validate and hash-lock APRA's identifier-bearing 30 August 2021 register",
    )
    add_database_arguments(historical_register)
    historical_register.add_argument("--source", type=Path, required=True)
    historical_register.add_argument("--data-root", type=Path, required=True)
    historical_register.add_argument("--retrieved-at", default=None)

    austender_report = sub.add_parser(
        "capture-austender-report",
        help="Validate and hash-lock the scoped AusTender report and write draft review packages",
    )
    add_database_arguments(austender_report)
    austender_report.add_argument("--source", type=Path, required=True)
    austender_report.add_argument("--data-root", type=Path, required=True)
    austender_report.add_argument("--output", type=Path, required=True)
    austender_report.add_argument("--retrieved-at", default=None)

    identity_decisions = sub.add_parser(
        "apra-2021-identity-decisions",
        help="Build a drift-locked review manifest for the 80 result-to-PUI mappings",
    )
    identity_decisions.add_argument("--continuity-report", type=Path, required=True)
    identity_decisions.add_argument("--output", type=Path, required=True)
    identity_decisions.add_argument("--generated-at", default=None)
    identity_decisions.add_argument("--approve", action="store_true")
    identity_decisions.add_argument("--reviewer")
    identity_decisions.add_argument("--authorization-note")

    tested_products = sub.add_parser(
        "ingest-apra-tested-products-2021",
        help="Ingest approved 2021 tested-product identities from the historical register",
    )
    add_database_arguments(tested_products)
    tested_products.add_argument("--source", type=Path, required=True)
    tested_products.add_argument("--decisions", type=Path, required=True)
    tested_products.add_argument("--data-root", type=Path, required=True)
    tested_products.add_argument("--retrieved-at", default=None)

    product_results = sub.add_parser(
        "ingest-apra-product-results-2021",
        help="Ingest approved 2021 product-level performance-test result events",
    )
    add_database_arguments(product_results)
    product_results.add_argument("--source", type=Path, required=True)
    product_results.add_argument("--decisions", type=Path, required=True)
    product_results.add_argument("--data-root", type=Path, required=True)
    product_results.add_argument("--retrieved-at", default=None)

    crosswalk = sub.add_parser(
        "apra-2021-product-crosswalk",
        help="Build a non-canonical name-match review artifact against current MySuper products",
    )
    crosswalk.add_argument("--historical-source", type=Path, required=True)
    crosswalk.add_argument("--current-source", type=Path, required=True)
    crosswalk.add_argument("--output", type=Path, required=True)
    crosswalk.add_argument("--generated-at", default=None)

    continuity = sub.add_parser(
        "apra-2021-identifier-continuity",
        help="Resolve 2021 results through the contemporaneous PUI register and assess current continuity",
    )
    continuity.add_argument("--historical-results", type=Path, required=True)
    continuity.add_argument("--historical-register", type=Path, required=True)
    continuity.add_argument("--current-register", type=Path, required=True)
    continuity.add_argument("--output", type=Path, required=True)
    continuity.add_argument("--generated-at", default=None)

    submission_batch = sub.add_parser(
        "submission-batch-validate",
        help="Validate a machine-readable submission batch and its source packages",
    )
    submission_batch.add_argument("--manifest", type=Path, required=True)

    submission_coverage = sub.add_parser(
        "submission-coverage-validate",
        help="Validate a submission coverage register and linked ingested batches",
    )
    submission_coverage.add_argument("--register", type=Path, required=True)

    submission_queue = sub.add_parser(
        "submission-import-queue",
        help="Build a deterministic, non-approving import queue from a coverage register",
    )
    submission_queue.add_argument("--register", type=Path, required=True)
    submission_queue.add_argument("--output", type=Path, required=True)

    double_coding = sub.add_parser(
        "double-coding-packet-validate",
        help="Verify source hashes, assignment completeness, and blinding controls",
    )
    double_coding.add_argument("--manifest", type=Path, required=True)
    double_coding.add_argument("--template", type=Path, required=True)
    double_coding.add_argument("--output", type=Path)

    correction_build = sub.add_parser(
        "claim-correction-build",
        help="Build a drift-locked manifest that replaces a verified claim without deleting it",
    )
    add_database_arguments(correction_build)
    correction_build.add_argument("--claim", required=True)
    correction_build.add_argument("--replacement", type=Path, required=True)
    correction_build.add_argument("--reason-code", required=True)
    correction_build.add_argument("--rationale", required=True)
    correction_build.add_argument("--output", type=Path, required=True)
    correction_build.add_argument("--generated-at", default=None)
    correction_build.add_argument("--approve", action="store_true")
    correction_build.add_argument("--reviewer")
    correction_build.add_argument("--authorization-note")

    correction_validate = sub.add_parser(
        "claim-correction-validate",
        help="Validate an approved claim correction against current canonical state",
    )
    add_database_arguments(correction_validate)
    correction_validate.add_argument("--manifest", type=Path, required=True)

    correction_apply = sub.add_parser(
        "claim-correction-apply",
        help="Atomically supersede a verified claim and create its reviewed successor",
    )
    add_database_arguments(correction_apply)
    correction_apply.add_argument("--manifest", type=Path, required=True)
    correction_apply.add_argument("--receipt", type=Path, required=True)
    correction_apply.add_argument("--applied-at", default=None)
    correction_apply.add_argument("--confirm-approved", action="store_true")

    source_batch = sub.add_parser(
        "source-review-batch-build",
        help="Build a complete entity, event, relationship or claim review batch for an ingest scope",
    )
    add_database_arguments(source_batch)
    source_batch.add_argument("--adapter", required=True)
    source_batch.add_argument("--scope-id", required=True)
    source_batch.add_argument(
        "--record-type", required=True, choices=["entity", "event", "relationship", "claim"]
    )
    source_batch.add_argument("--expected-count", required=True, type=int)
    source_batch.add_argument("--source-label", default="authoritative source")
    source_batch.add_argument("--output", type=Path, required=True)
    source_batch.add_argument("--generated-at", default=None)
    source_batch.add_argument("--approve", action="store_true")
    source_batch.add_argument("--reviewer")
    source_batch.add_argument("--authorization-note")

    evidence_search = sub.add_parser(
        "evidence-search", help="Search archived evidence-anchor text"
    )
    add_database_arguments(evidence_search)
    evidence_search.add_argument("--query", required=True)
    evidence_search.add_argument("--limit", type=int, default=20)

    entity_search = sub.add_parser(
        "entity-search", help="Find verified entities by name, alias, or external identifier"
    )
    add_database_arguments(entity_search)
    entity_search.add_argument("--query", required=True)
    entity_search.add_argument("--entity-type")
    entity_search.add_argument("--limit", type=int, default=20)

    entity_profile = sub.add_parser(
        "entity-profile", help="Read an entity's identity, network, event, and claim context"
    )
    add_database_arguments(entity_profile)
    entity_profile.add_argument("--entity", required=True)
    entity_profile.add_argument("--as-of")
    entity_profile.add_argument("--relationship-limit", type=int, default=100)
    entity_profile.add_argument("--event-limit", type=int, default=50)
    entity_profile.add_argument("--claim-limit", type=int, default=100)

    reform_list = sub.add_parser(
        "reform-list", help="List verified reforms with component and claim counts"
    )
    add_database_arguments(reform_list)
    reform_list.add_argument("--query")
    reform_list.add_argument("--limit", type=int, default=50)

    reform_components = sub.add_parser(
        "reform-components", help="Read a reform's component taxonomy and stance counts"
    )
    add_database_arguments(reform_components)
    reform_components.add_argument("--reform", required=True)

    reform_positions = sub.add_parser(
        "reform-positions", help="Read verified actor positions on a reform"
    )
    add_database_arguments(reform_positions)
    reform_positions.add_argument("--reform", required=True)
    reform_positions.add_argument("--actor")
    reform_positions.add_argument("--component-key")
    reform_positions.add_argument("--stance")
    reform_positions.add_argument("--as-of")
    reform_positions.add_argument("--limit", type=int, default=200)

    reform_compare = sub.add_parser(
        "reform-compare", help="Compare selected actors across reform components"
    )
    add_database_arguments(reform_compare)
    reform_compare.add_argument("--reform", required=True)
    reform_compare.add_argument("--actors", nargs="+", required=True)
    reform_compare.add_argument("--component-keys", nargs="+")
    reform_compare.add_argument("--as-of")

    claim_evidence = sub.add_parser(
        "claim-evidence", help="Trace a verified or explicitly requested superseded claim to evidence"
    )
    add_database_arguments(claim_evidence)
    claim_evidence.add_argument("--claim", required=True)
    claim_evidence.add_argument("--include-extracted-text", action="store_true")
    claim_evidence.add_argument("--include-superseded", action="store_true")
    claim_evidence.add_argument("--excerpt-chars", type=int, default=600)

    historical_outcomes = sub.add_parser(
        "historical-product-outcomes",
        help="List the evidence-backed APRA 2021 product outcomes with bounded filters",
    )
    add_database_arguments(historical_outcomes)
    historical_outcomes.add_argument("--result", choices=["pass", "fail"])
    historical_outcomes.add_argument(
        "--current-presence",
        choices=["present_in_current_snapshot", "not_present_in_current_snapshot"],
    )
    historical_outcomes.add_argument("--product-type")
    historical_outcomes.add_argument(
        "--match-confidence", choices=["high", "medium", "low"]
    )
    historical_outcomes.add_argument("--limit", type=int, default=200)

    historical_profile = sub.add_parser(
        "historical-product-profile",
        help="Read one exact APRA 2021 outcome by canonical product ID, PUI, or event ID",
    )
    add_database_arguments(historical_profile)
    historical_identifier = historical_profile.add_mutually_exclusive_group(required=True)
    historical_identifier.add_argument("--product")
    historical_identifier.add_argument("--pui")
    historical_identifier.add_argument("--event")

    historical_model = sub.add_parser(
        "historical-outcomes-read-model",
        help="Build the versioned APRA 2021 outcome/continuity application payload",
    )
    add_database_arguments(historical_model)
    historical_model.add_argument("--snapshot-date", required=True)
    historical_model.add_argument("--snapshot-sha256", required=True)
    historical_model.add_argument("--output", type=Path, required=True)

    procurement_contracts = sub.add_parser(
        "procurement-contracts",
        help="List evidence-backed MAS Panel contract notices with bounded filters",
    )
    add_database_arguments(procurement_contracts)
    procurement_contracts.add_argument("--agency")
    procurement_contracts.add_argument("--supplier")
    procurement_contracts.add_argument("--category")
    procurement_contracts.add_argument("--start-date-from")
    procurement_contracts.add_argument("--start-date-to")
    procurement_contracts.add_argument("--active-on")
    procurement_contracts.add_argument("--min-value-aud")
    procurement_contracts.add_argument("--max-value-aud")
    procurement_contracts.add_argument("--limit", type=int, default=200)

    procurement_contract = sub.add_parser(
        "procurement-contract",
        help="Read one exact MAS Panel contract notice and its evidence",
    )
    add_database_arguments(procurement_contract)
    procurement_contract.add_argument("--contract-notice", required=True)

    procurement_reconciliation = sub.add_parser(
        "procurement-reconciliation",
        help="Reconcile the archived workbook, ingest audit and canonical procurement state",
    )
    add_database_arguments(procurement_reconciliation)
    procurement_reconciliation.add_argument("--generated-at", default=None)
    procurement_reconciliation.add_argument("--json-output", type=Path, required=True)
    procurement_reconciliation.add_argument(
        "--markdown-output", type=Path, required=True
    )

    procurement_model = sub.add_parser(
        "procurement-landscape-read-model",
        help="Build the versioned Commonwealth procurement landscape payload",
    )
    add_database_arguments(procurement_model)
    procurement_model.add_argument("--snapshot-date", required=True)
    procurement_model.add_argument("--snapshot-sha256", required=True)
    procurement_model.add_argument("--generated-at", default=None)
    procurement_model.add_argument("--output", type=Path, required=True)

    historical_lineage = sub.add_parser(
        "historical-product-lineage-register",
        help="Create the evidence-first research register for 2021 PUIs absent from the current snapshot",
    )
    add_database_arguments(historical_lineage)
    historical_lineage.add_argument("--snapshot-date", required=True)
    historical_lineage.add_argument("--snapshot-sha256", required=True)
    historical_lineage.add_argument("--generated-at", default=None)
    historical_lineage.add_argument("--output", type=Path, required=True)

    explorer_data = sub.add_parser(
        "explorer-read-model",
        help="Build the versioned reform-position explorer payload from canonical queries",
    )
    add_database_arguments(explorer_data)
    explorer_data.add_argument("--reform", required=True)
    explorer_data.add_argument("--snapshot-date", required=True)
    explorer_data.add_argument("--snapshot-sha256", required=True)
    explorer_data.add_argument("--as-of")
    explorer_data.add_argument("--output", type=Path, required=True)

    corpus_qa = sub.add_parser(
        "corpus-qa",
        help="Audit a reform-position corpus and write machine-readable and human-readable evidence",
    )
    add_database_arguments(corpus_qa)
    corpus_qa.add_argument("--reform", required=True)
    corpus_qa.add_argument("--output", type=Path, required=True)
    corpus_qa.add_argument("--generated-at", default=None)
    corpus_qa.add_argument("--basename", default="reform-position-corpus-qa")

    phase2_exit = sub.add_parser(
        "phase2-exit-audit",
        help="Run the repeatable Phase 2 canonical-state and governance exit audit",
    )
    add_database_arguments(phase2_exit)
    phase2_exit.add_argument("--audit-date", required=True)
    phase2_exit.add_argument("--generated-at", default=None)
    phase2_exit.add_argument("--output", type=Path, required=True)

    reviews = sub.add_parser("review-list", help="List review queue items")
    add_database_arguments(reviews)
    reviews.add_argument("--status", default="open", choices=["open", "accepted", "rejected", "superseded"])

    create = sub.add_parser("review-create-entity", help="Accept an entity creation proposal")
    add_database_arguments(create)
    create.add_argument("--item", required=True)
    create.add_argument("--reviewer", required=True)
    create.add_argument("--notes", required=True)
    create.add_argument("--timestamp", default=None)

    match = sub.add_parser("review-match-entity", help="Match a proposal to an existing entity")
    add_database_arguments(match)
    match.add_argument("--item", required=True)
    match.add_argument("--entity", required=True)
    match.add_argument("--reviewer", required=True)
    match.add_argument("--notes", required=True)
    match.add_argument("--timestamp", default=None)

    reject = sub.add_parser("review-reject", help="Reject a review queue item")
    add_database_arguments(reject)
    reject.add_argument("--item", required=True)
    reject.add_argument("--reviewer", required=True)
    reject.add_argument("--notes", required=True)
    reject.add_argument("--timestamp", default=None)

    supersede = sub.add_parser(
        "review-supersede",
        help="Supersede open review queue items that have been replaced by corrected proposals",
    )
    add_database_arguments(supersede)
    supersede.add_argument("--items", nargs="+", required=True)
    supersede.add_argument("--reviewer", required=True)
    supersede.add_argument("--notes", required=True)
    supersede.add_argument("--timestamp", default=None)

    export = sub.add_parser("export", help="Write deterministic canonical and audit exports")
    add_database_arguments(export)
    export.add_argument("--output", type=Path, required=True)
    export.add_argument("--snapshot-date", required=True)
    export.add_argument("--generated-at", default=None)

    obsidian = sub.add_parser(
        "obsidian-export",
        help="Generate stable-ID Obsidian views from a canonical snapshot",
    )
    obsidian.add_argument("--snapshot", type=Path, required=True)
    obsidian.add_argument("--output", type=Path, required=True)

    demo = sub.add_parser("demo-build", help="Build the deterministic Phase 1 demonstration")
    add_database_arguments(demo)
    demo.add_argument("--data-root", type=Path, required=True)
    demo.add_argument("--output", type=Path, required=True)
    demo.add_argument("--timestamp", default="2026-09-10T15:00:00Z")
    demo.add_argument("--snapshot-date", default="2026-09-10")
    return command


def main() -> int:
    args = parser().parse_args()
    if args.command == "obsidian-export":
        print(
            json.dumps(
                build_obsidian_export(args.snapshot, args.output),
                sort_keys=True,
                indent=2,
            )
        )
        return 0
    if args.command == "submission-coverage-validate":
        print(
            json.dumps(
                validate_submission_coverage_register(args.register),
                sort_keys=True,
                indent=2,
            )
        )
        return 0
    if args.command == "submission-import-queue":
        queue = build_submission_import_queue(args.register)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(queue, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        print(
            json.dumps(
                {
                    "register_id": queue["register_id"],
                    "counts": queue["counts"],
                    "output": args.output.as_posix(),
                },
                sort_keys=True,
                indent=2,
            )
        )
        return 0
    if args.command == "submission-batch-validate":
        print(
            json.dumps(
                validate_submission_batch_manifest(args.manifest),
                sort_keys=True,
                indent=2,
            )
        )
        return 0
    if args.command == "double-coding-packet-validate":
        report = validate_blind_double_coding_packet(args.manifest, args.template)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )
        print(
            json.dumps(
                report,
                sort_keys=True,
                indent=2,
            )
        )
        return 0
    if args.command == "apra-2021-product-crosswalk":
        written = write_apra_2021_product_crosswalk(
            args.historical_source,
            args.current_source,
            output_dir=args.output,
            generated_at=args.generated_at or now_utc(),
        )
        print(
            json.dumps(
                {
                    "json_path": written["json_path"].as_posix(),
                    "markdown_path": written["markdown_path"].as_posix(),
                    "controls": written["report"]["controls"],
                },
                sort_keys=True,
                indent=2,
            )
        )
        return 0
    if args.command == "apra-2021-identity-decisions":
        manifest = write_apra_2021_identity_decisions(
            args.continuity_report,
            args.output,
            generated_at=args.generated_at or now_utc(),
            approved=args.approve,
            reviewer=args.reviewer,
            authorization_note=args.authorization_note,
        )
        print(
            json.dumps(
                {
                    "output": args.output.as_posix(),
                    "status": manifest["status"],
                    "decision_counts": manifest["decision_counts"],
                },
                sort_keys=True,
                indent=2,
            )
        )
        return 0
    if args.command == "apra-2021-identifier-continuity":
        written = write_apra_2021_identifier_continuity(
            args.historical_results,
            args.historical_register,
            args.current_register,
            output_dir=args.output,
            generated_at=args.generated_at or now_utc(),
        )
        print(
            json.dumps(
                {
                    "json_path": written["json_path"].as_posix(),
                    "markdown_path": written["markdown_path"].as_posix(),
                    "controls": written["report"]["controls"],
                },
                sort_keys=True,
                indent=2,
            )
        )
        return 0
    target, schema = database_options(args)
    if args.command == "init-db":
        timestamp = args.timestamp or now_utc()
        connection = initialize(target, timestamp=timestamp, schema=schema)
        try:
            if args.load_phase0:
                load_fixture(connection, PHASE0_FIXTURE)
        finally:
            connection.close()
        print(f"initialized {connection.backend}" + (f" schema={schema}" if schema else ""))
        return 0

    if args.command == "demo-build":
        result = build_demo(
            database_target=target,
            data_root=args.data_root,
            output_dir=args.output,
            timestamp=args.timestamp,
            snapshot_date=args.snapshot_date,
            schema=schema,
        )
        print(json.dumps(result, sort_keys=True, indent=2))
        return 0

    connection = connect(target, schema=schema)
    try:
        if args.command == "ingest-apra":
            result = ingest_apra_file(
                connection,
                source_path=args.source,
                data_root=args.data_root,
                retrieved_at=args.retrieved_at or now_utc(),
                scope_path=args.scope,
            )
        elif args.command == "ingest-apra-governance":
            result = ingest_apra_governance_file(
                connection,
                source_path=args.source,
                scope_path=args.scope,
                data_root=args.data_root,
                retrieved_at=args.retrieved_at or now_utc(),
            )
        elif args.command == "ingest-apra-mysuper-products":
            result = ingest_apra_mysuper_file(
                connection,
                source_path=args.source,
                scope_path=args.scope,
                data_root=args.data_root,
                retrieved_at=args.retrieved_at or now_utc(),
            )
        elif args.command == "prepare-apra-scope":
            result = prepare_apra_scope(
                connection,
                source_path=args.source,
                output_path=args.output,
                data_root=args.data_root,
                extract_date=args.extract_date,
                retrieved_at=args.retrieved_at or now_utc(),
            )
        elif args.command == "apra-report":
            generated_at = args.generated_at or now_utc()
            written = write_apra_review_report(
                connection,
                scope=load_apra_scope(args.scope),
                output_dir=args.output,
                generated_at=generated_at,
                filename_prefix=args.filename_prefix,
            )
            result = {
                "json_path": written["json_path"].as_posix(),
                "markdown_path": written["markdown_path"].as_posix(),
                "scope_id": written["report"]["scope_id"],
                "ingest": written["report"]["ingest"],
                "identity_checks": written["report"]["identity_checks"],
            }
        elif args.command == "apra-review-batch-build":
            generated_at = args.generated_at or now_utc()
            batch = build_apra_review_batch(
                connection,
                scope=load_apra_scope(args.scope),
                generated_at=generated_at,
                approved=args.approve,
                reviewer=args.reviewer,
                authorization_note=args.authorization_note,
            )
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(batch, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )
            result = {
                "batch_id": batch["batch_id"],
                "status": batch["status"],
                "decision_counts": batch["decision_counts"],
                "output": args.output.as_posix(),
            }
        elif args.command in {
            "apra-licensee-review-batch-build",
            "apra-relationship-review-batch-build",
            "apra-product-review-batch-build",
            "apra-product-offer-review-batch-build",
        }:
            generated_at = args.generated_at or now_utc()
            builder = {
                "apra-licensee-review-batch-build": build_apra_licensee_review_batch,
                "apra-relationship-review-batch-build": build_apra_relationship_review_batch,
                "apra-product-review-batch-build": build_apra_product_review_batch,
                "apra-product-offer-review-batch-build": build_apra_product_offer_review_batch,
            }[args.command]
            batch = builder(
                connection,
                scope=load_apra_scope(args.scope),
                generated_at=generated_at,
                approved=args.approve,
                reviewer=args.reviewer,
                authorization_note=args.authorization_note,
            )
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(batch, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )
            result = {
                "batch_id": batch["batch_id"],
                "status": batch["status"],
                "decision_counts": batch["decision_counts"],
                "output": args.output.as_posix(),
            }
        elif args.command == "apra-governance-report":
            written = write_apra_governance_report(
                connection,
                scope=load_apra_scope(args.scope),
                output_dir=args.output,
                generated_at=args.generated_at or now_utc(),
            )
            result = {
                "json_path": written["json_path"].as_posix(),
                "markdown_path": written["markdown_path"].as_posix(),
                "coverage": written["report"]["coverage"],
                "checks": written["report"]["checks"],
            }
        elif args.command == "apra-mysuper-report":
            written = write_apra_mysuper_report(
                connection,
                scope=load_apra_scope(args.scope),
                output_dir=args.output,
                generated_at=args.generated_at or now_utc(),
            )
            result = {
                "json_path": written["json_path"].as_posix(),
                "markdown_path": written["markdown_path"].as_posix(),
                "coverage": written["report"]["coverage"],
                "checks": written["report"]["checks"],
            }
        elif args.command == "review-batch-apply":
            if not args.confirm_approved:
                raise SystemExit("review-batch-apply requires --confirm-approved")
            manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
            receipt = apply_review_batch(
                connection,
                manifest,
                applied_at=args.applied_at or now_utc(),
            )
            args.receipt.parent.mkdir(parents=True, exist_ok=True)
            args.receipt.write_text(
                json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )
            result = {
                "batch_id": receipt["batch_id"],
                "status": receipt["status"],
                "counts": receipt["counts"],
                "receipt": args.receipt.as_posix(),
            }
        elif args.command == "ingest-treasury":
            result = ingest_treasury_file(
                connection,
                source_path=args.source,
                canonical_url=args.url,
                data_root=args.data_root,
                retrieved_at=args.retrieved_at or now_utc(),
            )
        elif args.command == "ingest-policy-document":
            result = ingest_policy_document_file(
                connection,
                source_path=args.source,
                package_path=args.package,
                data_root=args.data_root,
                retrieved_at=args.retrieved_at or now_utc(),
            )
        elif args.command == "reform-components-load":
            component_ids = load_reform_components(
                connection,
                load_component_manifest(args.manifest),
                loaded_at=args.loaded_at or now_utc(),
            )
            result = {"component_ids": component_ids, "count": len(component_ids)}
        elif args.command == "ingest-treasury-capture":
            result = ingest_treasury_capture_file(
                connection,
                source_path=args.source,
                data_root=args.data_root,
                retrieved_at=args.retrieved_at or now_utc(),
            )
        elif args.command == "ingest-apra-performance-results-2021":
            result = ingest_apra_performance_results_2021_file(
                connection,
                source_path=args.source,
                data_root=args.data_root,
                retrieved_at=args.retrieved_at or now_utc(),
            )
        elif args.command == "capture-apra-mysuper-register-2021":
            result = capture_apra_mysuper_register_2021_file(
                connection,
                source_path=args.source,
                data_root=args.data_root,
                retrieved_at=args.retrieved_at or now_utc(),
            )
        elif args.command == "capture-austender-report":
            generated_at = args.retrieved_at or now_utc()
            captured = capture_austender_report_file(
                connection,
                source_path=args.source,
                data_root=args.data_root,
                retrieved_at=generated_at,
            )
            written = write_austender_review_packages(
                connection,
                result=captured["result"],
                manifest=captured["manifest"],
                output_dir=args.output,
                generated_at=generated_at,
            )
            result = {
                "manifest": captured["manifest"],
                "coverage": written["packages"]["coverage"]["proposal_accounting"],
                "identity_review": written["identity_path"].as_posix(),
                "contract_proposals": written["contracts_path"].as_posix(),
                "coverage_json": written["coverage_json_path"].as_posix(),
                "coverage_markdown": written["coverage_markdown_path"].as_posix(),
            }
        elif args.command == "ingest-apra-tested-products-2021":
            result = ingest_apra_tested_products_2021_file(
                connection,
                source_path=args.source,
                decisions_path=args.decisions,
                data_root=args.data_root,
                retrieved_at=args.retrieved_at or now_utc(),
            )
        elif args.command == "ingest-apra-product-results-2021":
            result = ingest_apra_product_results_2021_file(
                connection,
                source_path=args.source,
                decisions_path=args.decisions,
                data_root=args.data_root,
                retrieved_at=args.retrieved_at or now_utc(),
            )
        elif args.command == "source-review-batch-build":
            generated_at = args.generated_at or now_utc()
            shared = {
                "scope_id": args.scope_id,
                "adapter_name": args.adapter,
                "generated_at": generated_at,
                "approved": args.approve,
                "reviewer": args.reviewer,
                "authorization_note": args.authorization_note,
                "source_label": args.source_label,
            }
            if args.record_type == "entity":
                batch = build_source_entity_review_batch(
                    connection,
                    expected_entity_count=args.expected_count,
                    **shared,
                )
            elif args.record_type == "event":
                batch = build_source_event_review_batch(
                    connection,
                    expected_event_count=args.expected_count,
                    **shared,
                )
            elif args.record_type == "claim":
                batch = build_source_claim_review_batch(
                    connection,
                    expected_claim_count=args.expected_count,
                    **shared,
                )
            else:
                batch = build_source_relationship_review_batch(
                    connection,
                    expected_relationship_count=args.expected_count,
                    **shared,
                )
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(batch, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )
            result = {
                "batch_id": batch["batch_id"],
                "status": batch["status"],
                "decision_counts": batch["decision_counts"],
                "output": args.output.as_posix(),
            }
        elif args.command == "evidence-search":
            result = search_evidence_anchors(
                connection,
                args.query,
                limit=args.limit,
            )
        elif args.command == "entity-search":
            result = search_entities(
                connection,
                args.query,
                entity_type=args.entity_type,
                limit=args.limit,
            )
        elif args.command == "entity-profile":
            result = get_entity_profile(
                connection,
                args.entity,
                as_of=args.as_of,
                relationship_limit=args.relationship_limit,
                event_limit=args.event_limit,
                claim_limit=args.claim_limit,
            )
        elif args.command == "reform-list":
            result = list_reforms(connection, query=args.query, limit=args.limit)
        elif args.command == "reform-components":
            result = get_reform_components(connection, args.reform)
        elif args.command == "reform-positions":
            result = get_actor_positions(
                connection,
                args.reform,
                actor_id=args.actor,
                component_key=args.component_key,
                stance=args.stance,
                as_of=args.as_of,
                limit=args.limit,
            )
        elif args.command == "reform-compare":
            result = compare_actor_positions(
                connection,
                args.reform,
                args.actors,
                component_keys=args.component_keys,
                as_of=args.as_of,
            )
        elif args.command == "claim-evidence":
            result = trace_claim_evidence(
                connection,
                args.claim,
                include_superseded=args.include_superseded,
                include_extracted_text=args.include_extracted_text,
                excerpt_chars=args.excerpt_chars,
            )
        elif args.command == "historical-product-outcomes":
            result = list_historical_product_outcomes(
                connection,
                result=args.result,
                current_presence=args.current_presence,
                product_type=args.product_type,
                match_confidence=args.match_confidence,
                limit=args.limit,
            )
        elif args.command == "historical-product-profile":
            result = get_historical_product_outcome(
                connection,
                product_id=args.product,
                product_unique_identifier=args.pui,
                event_id=args.event,
            )
        elif args.command == "procurement-contracts":
            result = list_procurement_contracts(
                connection,
                agency_id=args.agency,
                supplier_id=args.supplier,
                category=args.category,
                start_date_from=args.start_date_from,
                start_date_to=args.start_date_to,
                active_on=args.active_on,
                min_value_aud=args.min_value_aud,
                max_value_aud=args.max_value_aud,
                limit=args.limit,
            )
        elif args.command == "procurement-contract":
            result = get_procurement_contract(connection, args.contract_notice)
        elif args.command == "procurement-reconciliation":
            report = build_procurement_reconciliation(
                connection, generated_at=args.generated_at or now_utc()
            )
            written = write_procurement_reconciliation(
                report,
                json_path=args.json_output,
                markdown_path=args.markdown_output,
            )
            result = {
                "status": written["status"],
                "sha256": written["sha256"],
                "json": written["json"].as_posix(),
                "markdown": written["markdown"].as_posix(),
                "canonical_write_performed": False,
                "mcp_deployment_performed": False,
            }
        elif args.command == "procurement-landscape-read-model":
            model = build_procurement_landscape_model(
                connection,
                snapshot_date=args.snapshot_date,
                snapshot_sha256=args.snapshot_sha256,
                generated_at=args.generated_at or now_utc(),
            )
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(model, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )
            result = {
                "schema_version": model["schemaVersion"],
                "dataset_id": model["dataSource"]["datasetId"],
                "stats": model["stats"],
                "reconciliation": model["reconciliation"],
                "output": args.output.as_posix(),
                "canonical_write_performed": False,
                "mcp_deployment_performed": False,
            }
        elif args.command == "historical-outcomes-read-model":
            model = build_historical_product_outcomes_model(
                connection,
                snapshot_date=args.snapshot_date,
                snapshot_sha256=args.snapshot_sha256,
            )
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(model, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )
            result = {
                "schema_version": model["schemaVersion"],
                "dataset_id": model["dataSource"]["datasetId"],
                "stats": model["stats"],
                "output": args.output.as_posix(),
            }
        elif args.command == "historical-product-lineage-register":
            written = write_historical_product_lineage_register(
                connection,
                snapshot_date=args.snapshot_date,
                snapshot_sha256=args.snapshot_sha256,
                generated_at=args.generated_at or now_utc(),
                output_path=args.output,
            )
            result = {
                "output": written["output"].as_posix(),
                "sha256": written["sha256"],
                "counts": written["counts"],
            }
        elif args.command == "explorer-read-model":
            model = build_reform_position_explorer_model(
                connection,
                args.reform,
                snapshot_date=args.snapshot_date,
                snapshot_sha256=args.snapshot_sha256,
                as_of=args.as_of,
            )
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(model, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )
            result = {
                "schema_version": model["schemaVersion"],
                "reform_id": model["reform"]["reformId"],
                "stats": model["stats"],
                "output": args.output.as_posix(),
            }
        elif args.command == "corpus-qa":
            report = audit_reform_corpus(connection, args.reform)
            written = write_corpus_qa(
                report,
                output_dir=args.output,
                generated_at=args.generated_at or now_utc(),
                basename=args.basename,
            )
            result = {
                "automated_status": report["automated_status"],
                "human_review_status": report["human_review_status"],
                "counts": report["counts"],
                "json_path": written["json_path"].as_posix(),
                "markdown_path": written["markdown_path"].as_posix(),
            }
        elif args.command == "phase2-exit-audit":
            report = audit_phase2_exit(
                connection,
                audit_date=args.audit_date,
                generated_at=args.generated_at or now_utc(),
            )
            written = write_phase2_exit_audit(report, output_dir=args.output)
            result = {
                "status": report["status"],
                "counts": report["counts"],
                "json_path": written["json_path"].as_posix(),
                "markdown_path": written["markdown_path"].as_posix(),
            }
        elif args.command == "claim-correction-build":
            replacement = json.loads(args.replacement.read_text(encoding="utf-8"))
            manifest = build_claim_correction_manifest(
                connection,
                predecessor_claim_id=args.claim,
                replacement=replacement,
                reason_code=args.reason_code,
                rationale=args.rationale,
                generated_at=args.generated_at or now_utc(),
                approved=args.approve,
                reviewer=args.reviewer,
                authorization_note=args.authorization_note,
            )
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )
            result = {
                "correction_id": manifest["correction_id"],
                "status": manifest["status"],
                "predecessor_claim_id": manifest["precondition"]["predecessor_claim_id"],
                "replacement_claim_id": manifest["replacement"]["claim_id"],
                "output": args.output.as_posix(),
            }
        elif args.command == "claim-correction-validate":
            result = validate_claim_correction_manifest(
                connection,
                load_correction_manifest(args.manifest),
            )
        elif args.command == "claim-correction-apply":
            if not args.confirm_approved:
                raise SystemExit("claim-correction-apply requires --confirm-approved")
            receipt = apply_claim_correction(
                connection,
                load_correction_manifest(args.manifest),
                applied_at=args.applied_at or now_utc(),
            )
            args.receipt.parent.mkdir(parents=True, exist_ok=True)
            args.receipt.write_text(
                json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )
            result = {**receipt, "receipt": args.receipt.as_posix()}
        elif args.command == "review-list":
            rows = connection.execute(
                "SELECT * FROM review_queue WHERE status = ? ORDER BY priority DESC, queue_item_id",
                (args.status,),
            ).fetchall()
            result = [dict(row) for row in rows]
            for row in result:
                row["payload"] = decode_json(row["payload"])
        elif args.command == "review-create-entity":
            result = {
                "entity_id": accept_entity_create(
                    connection, args.item, reviewer=args.reviewer,
                    timestamp=args.timestamp or now_utc(), notes=args.notes,
                )
            }
        elif args.command == "review-match-entity":
            accept_entity_match(
                connection, args.item, canonical_entity_id=args.entity,
                reviewer=args.reviewer, timestamp=args.timestamp or now_utc(), notes=args.notes,
            )
            result = {"matched_to": args.entity}
        elif args.command == "review-reject":
            reject_review_item(
                connection, args.item, reviewer=args.reviewer,
                timestamp=args.timestamp or now_utc(), notes=args.notes,
            )
            result = {"rejected": args.item}
        elif args.command == "review-supersede":
            superseded = supersede_review_items(
                connection,
                args.items,
                reviewer=args.reviewer,
                timestamp=args.timestamp or now_utc(),
                notes=args.notes,
            )
            result = {"superseded": superseded, "items": args.items}
        elif args.command == "export":
            exported = write_exports(
                connection, output_dir=args.output, snapshot_date=args.snapshot_date,
                generated_at=args.generated_at or now_utc(),
            )
            result = {key: value.as_posix() if isinstance(value, Path) else value for key, value in exported.items()}
        else:
            raise AssertionError(args.command)
    finally:
        connection.close()
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
