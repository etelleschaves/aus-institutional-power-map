"""Reproducible corpus-level quality assurance for reform-position claims."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

from .db import Database, decode_json, normalize_json_value


def _check(
    check_id: str,
    title: str,
    failures: Iterable[dict[str, Any]],
    *,
    expectation: str,
) -> dict[str, Any]:
    details = list(failures)
    return {
        "check_id": check_id,
        "title": title,
        "status": "pass" if not details else "fail",
        "expectation": expectation,
        "failure_count": len(details),
        "failures": details,
    }


def _claim_rows(connection: Database, reform_id: str) -> list[dict[str, Any]]:
    rows = connection.execute(
        """
        SELECT c.claim_id, c.claimant_id, actor.canonical_name AS actor_name,
               actor.entity_type AS actor_type, actor.entity_subtypes,
               c.reform_id, c.component_id, rc.component_key,
               rc.name AS component_name, rc.reform_id AS component_reform_id,
               c.submission_event_id, ev.name AS submission_event_name,
               ev.event_date AS submission_date, c.claim_kind, c.stance,
               c.statement, c.reasons, c.valid_from, c.valid_to,
               c.assertion_type, c.review_status, c.confidence
        FROM claims c
        JOIN entities actor ON actor.entity_id = c.claimant_id
        JOIN reform_components rc ON rc.component_id = c.component_id
        LEFT JOIN events ev ON ev.event_id = c.submission_event_id
        WHERE c.reform_id = ? AND c.review_status <> 'superseded'
        ORDER BY lower(actor.canonical_name), rc.sort_order, c.claim_kind, c.claim_id
        """,
        (reform_id,),
    ).fetchall()
    claims = []
    for row in rows:
        claim = dict(row)
        claim["entity_subtypes"] = decode_json(claim["entity_subtypes"])
        claim["reasons"] = decode_json(claim["reasons"])
        claims.append(normalize_json_value(claim))
    return claims


def audit_reform_corpus(connection: Database, reform_id: str) -> dict[str, Any]:
    """Audit canonical reform claims and return machine-readable QA evidence."""
    reform_row = connection.execute(
        """
        SELECT entity_id, canonical_name, review_status, status
        FROM entities WHERE entity_id = ? AND entity_type = 'reform'
        """,
        (reform_id,),
    ).fetchone()
    if reform_row is None:
        raise ValueError(f"Unknown reform entity: {reform_id}")
    reform = normalize_json_value(dict(reform_row))
    components = [
        normalize_json_value(dict(row))
        for row in connection.execute(
            """
            SELECT component_id, component_key, name, sort_order, review_status
            FROM reform_components
            WHERE reform_id = ?
            ORDER BY sort_order, component_id
            """,
            (reform_id,),
        ).fetchall()
    ]
    if not components:
        raise ValueError(f"Reform has no components: {reform_id}")
    claims = _claim_rows(connection, reform_id)
    claim_ids = [claim["claim_id"] for claim in claims]
    actor_ids = sorted({claim["claimant_id"] for claim in claims})

    evidence_by_claim: dict[str, list[dict[str, Any]]] = defaultdict(list)
    if claim_ids:
        placeholders = ",".join("?" for _ in claim_ids)
        evidence_rows = connection.execute(
            f"""
            SELECT ce.claim_id, ce.evidence_source_id, ce.anchor_id,
                   a.evidence_source_id AS anchor_source_id, a.locator,
                   a.paraphrase, a.extracted_text, es.title AS source_title,
                   es.publisher, es.review_status AS source_review_status,
                   es.snapshot_status
            FROM claim_evidence ce
            JOIN evidence_anchors a ON a.anchor_id = ce.anchor_id
            JOIN evidence_sources es ON es.evidence_source_id = ce.evidence_source_id
            WHERE ce.claim_id IN ({placeholders})
            ORDER BY ce.claim_id, ce.evidence_source_id, a.locator, ce.anchor_id
            """,
            claim_ids,
        ).fetchall()
        for row in evidence_rows:
            evidence_by_claim[row["claim_id"]].append(normalize_json_value(dict(row)))

    checks = []
    checks.append(
        _check(
            "verified_claims",
            "Every canonical claim is verified",
            (
                {"claim_id": claim["claim_id"], "review_status": claim["review_status"]}
                for claim in claims
                if claim["review_status"] != "verified"
            ),
            expectation="All canonical claims in the analytical corpus have review_status=verified.",
        )
    )
    checks.append(
        _check(
            "declared_positions",
            "Position claims retain declared assertion semantics",
            (
                {
                    "claim_id": claim["claim_id"],
                    "claim_kind": claim["claim_kind"],
                    "assertion_type": claim["assertion_type"],
                }
                for claim in claims
                if claim["claim_kind"] == "position" and claim["assertion_type"] != "declared"
            ),
            expectation="A public position is encoded as declared, not observed influence or effect.",
        )
    )
    checks.append(
        _check(
            "component_reform_consistency",
            "Every claim component belongs to the same reform",
            (
                {
                    "claim_id": claim["claim_id"],
                    "reform_id": claim["reform_id"],
                    "component_reform_id": claim["component_reform_id"],
                }
                for claim in claims
                if claim["reform_id"] != claim["component_reform_id"]
            ),
            expectation="claim.reform_id equals reform_component.reform_id.",
        )
    )
    checks.append(
        _check(
            "claim_evidence",
            "Every verified claim has precise evidence",
            (
                {"claim_id": claim["claim_id"]}
                for claim in claims
                if not evidence_by_claim.get(claim["claim_id"])
            ),
            expectation="At least one claim_evidence link exists for every claim.",
        )
    )
    checks.append(
        _check(
            "anchor_source_consistency",
            "Every evidence anchor belongs to the linked source",
            (
                {
                    "claim_id": claim_id,
                    "anchor_id": evidence["anchor_id"],
                    "linked_source_id": evidence["evidence_source_id"],
                    "anchor_source_id": evidence["anchor_source_id"],
                }
                for claim_id, evidence_items in evidence_by_claim.items()
                for evidence in evidence_items
                if evidence["evidence_source_id"] != evidence["anchor_source_id"]
            ),
            expectation="claim_evidence.evidence_source_id equals the anchor's evidence_source_id.",
        )
    )
    checks.append(
        _check(
            "anchor_precision",
            "Every claim anchor has a locator, paraphrase and extracted text",
            (
                {
                    "claim_id": claim_id,
                    "anchor_id": evidence["anchor_id"],
                    "locator_present": bool(str(evidence.get("locator") or "").strip()),
                    "paraphrase_present": bool(str(evidence.get("paraphrase") or "").strip()),
                    "extracted_text_present": bool(str(evidence.get("extracted_text") or "").strip()),
                }
                for claim_id, evidence_items in evidence_by_claim.items()
                for evidence in evidence_items
                if not str(evidence.get("locator") or "").strip()
                or not str(evidence.get("paraphrase") or "").strip()
                or not str(evidence.get("extracted_text") or "").strip()
            ),
            expectation="Claim anchors are exact and independently inspectable.",
        )
    )
    checks.append(
        _check(
            "submission_event",
            "Every position claim links to a submission event",
            (
                {"claim_id": claim["claim_id"]}
                for claim in claims
                if claim["claim_kind"] == "position" and not claim["submission_event_id"]
            ),
            expectation="Position claims identify the source event that carried the declaration.",
        )
    )

    participant_failures = []
    reform_event_failures = []
    submission_relationship_failures = []
    for claim in claims:
        event_id = claim["submission_event_id"]
        if not event_id:
            continue
        participant = connection.execute(
            """
            SELECT role FROM event_participants
            WHERE event_id = ? AND entity_id = ?
              AND role IN ('submitter', 'joint_submitter')
            ORDER BY role
            LIMIT 1
            """,
            (event_id, claim["claimant_id"]),
        ).fetchone()
        if participant is None:
            participant_failures.append(
                {
                    "claim_id": claim["claim_id"],
                    "event_id": event_id,
                    "claimant_id": claim["claimant_id"],
                }
            )
        reform_link = connection.execute(
            "SELECT 1 FROM event_reforms WHERE event_id = ? AND reform_id = ?",
            (event_id, reform_id),
        ).fetchone()
        if reform_link is None:
            reform_event_failures.append(
                {"claim_id": claim["claim_id"], "event_id": event_id, "reform_id": reform_id}
            )
        joint_arrangement = (
            "joint_policy_submission" in claim["entity_subtypes"]
            and participant is not None
            and participant["role"] == "joint_submitter"
        )
        if not joint_arrangement:
            relationship = connection.execute(
                """
                SELECT r.relationship_id
                FROM relationships r
                JOIN relationship_events re ON re.relationship_id = r.relationship_id
                WHERE r.subject_id = ? AND r.predicate = 'SUBMITS_TO'
                  AND r.object_id = ? AND r.reform_id = ?
                  AND r.review_status = 'verified' AND re.event_id = ?
                ORDER BY r.relationship_id
                LIMIT 1
                """,
                (claim["claimant_id"], reform_id, reform_id, event_id),
            ).fetchone()
            if relationship is None:
                submission_relationship_failures.append(
                    {
                        "claim_id": claim["claim_id"],
                        "claimant_id": claim["claimant_id"],
                        "event_id": event_id,
                        "reform_id": reform_id,
                    }
                )
    checks.append(
        _check(
            "claimant_event_participation",
            "Every claimant is a submitter in its linked event",
            participant_failures,
            expectation="event_participants links claimant and submission event with role=submitter or joint_submitter.",
        )
    )
    checks.append(
        _check(
            "event_reform_link",
            "Every submission event is linked to the reform",
            reform_event_failures,
            expectation="event_reforms links the submission event to the claim reform.",
        )
    )
    checks.append(
        _check(
            "submission_relationship",
            "Institutional claimants have a verified event-backed SUBMITS_TO relationship",
            submission_relationship_failures,
            expectation="Persistent institutional claimants have a verified claimant-to-reform edge based on the same event; a document-specific joint_policy_submission arrangement is represented by its joint_submitter event role instead.",
        )
    )

    temporal_failures = []
    for claim in claims:
        if claim["submission_date"] and claim["valid_from"]:
            if claim["submission_date"] != claim["valid_from"]:
                temporal_failures.append(
                    {
                        "claim_id": claim["claim_id"],
                        "submission_date": claim["submission_date"],
                        "valid_from": claim["valid_from"],
                    }
                )
    checks.append(
        _check(
            "claim_event_dates",
            "Dated claims begin on their dated submission event",
            temporal_failures,
            expectation="When both dates are known, claim.valid_from equals event.event_date.",
        )
    )

    duplicate_groups: dict[tuple[str, str, str, str], list[str]] = defaultdict(list)
    for claim in claims:
        duplicate_groups[
            (
                claim["claimant_id"],
                claim["component_id"],
                claim["submission_event_id"] or "",
                claim["claim_kind"],
            )
        ].append(claim["claim_id"])
    checks.append(
        _check(
            "semantic_duplicates",
            "No actor/component/source-context claim is double counted",
            (
                {"semantic_key": list(key), "claim_ids": values}
                for key, values in sorted(duplicate_groups.items())
                if len(values) > 1
            ),
            expectation="At most one claim exists per claimant, component, submission event and claim kind.",
        )
    )

    identifier_collisions = []
    if actor_ids:
        actor_placeholders = ",".join("?" for _ in actor_ids)
        rows = connection.execute(
            f"""
            SELECT system, normalized_value, COUNT(DISTINCT entity_id) AS entity_count
            FROM external_identifiers
            WHERE entity_id IN ({actor_placeholders})
            GROUP BY system, normalized_value
            HAVING COUNT(DISTINCT entity_id) > 1
            ORDER BY system, normalized_value
            """,
            actor_ids,
        ).fetchall()
        identifier_collisions = [normalize_json_value(dict(row)) for row in rows]
    checks.append(
        _check(
            "actor_identifier_collisions",
            "Claim actors do not share authoritative identifiers",
            identifier_collisions,
            expectation="No external identifier resolves to multiple claim actors.",
        )
    )

    reasons_failures = [
        {"claim_id": claim["claim_id"]}
        for claim in claims
        if not claim["reasons"] or any(not str(reason).strip() for reason in claim["reasons"])
    ]
    checks.append(
        _check(
            "declared_reasons",
            "Every claim retains at least one non-empty declared reason",
            reasons_failures,
            expectation="Claims preserve the source's stated rationale rather than stance alone.",
        )
    )

    supersession_failures = [
        normalize_json_value(dict(row))
        for row in connection.execute(
            """
            SELECT predecessor.claim_id AS predecessor_claim_id,
                   cc.correction_id, cc.replacement_claim_id,
                   replacement.reform_id AS replacement_reform_id,
                   replacement.review_status AS replacement_review_status
            FROM claims predecessor
            LEFT JOIN claim_corrections cc
              ON cc.predecessor_claim_id = predecessor.claim_id
            LEFT JOIN claims replacement
              ON replacement.claim_id = cc.replacement_claim_id
            WHERE predecessor.reform_id = ?
              AND predecessor.review_status = 'superseded'
              AND (
                    cc.correction_id IS NULL
                 OR replacement.claim_id IS NULL
                 OR replacement.reform_id <> predecessor.reform_id
                 OR replacement.review_status <> 'verified'
              )
            ORDER BY predecessor.claim_id
            """,
            (reform_id,),
        ).fetchall()
    ]
    checks.append(
        _check(
            "superseded_claim_lineage",
            "Every superseded claim has a verified, same-reform successor",
            supersession_failures,
            expectation="Superseded claims remain stored and link through an approved correction record to a separately identified verified successor.",
        )
    )

    component_keys = [component["component_key"] for component in components]
    actor_names = {claim["claimant_id"]: claim["actor_name"] for claim in claims}
    recorded_cells = {(claim["claimant_id"], claim["component_key"]) for claim in claims}
    missing_cells = [
        {
            "actor_id": actor_id,
            "actor_name": actor_names[actor_id],
            "component_key": component_key,
            "meaning": "no encoded claim; not opposition or neutrality",
        }
        for actor_id in actor_ids
        for component_key in component_keys
        if (actor_id, component_key) not in recorded_cells
    ]

    calibration_sample = []
    for component in components:
        for stance in sorted({claim["stance"] for claim in claims}):
            candidates = [
                claim
                for claim in claims
                if claim["component_id"] == component["component_id"]
                and claim["stance"] == stance
            ]
            if not candidates:
                continue
            selected = min(candidates, key=lambda claim: claim["claim_id"])
            calibration_sample.append(
                {
                    "claim_id": selected["claim_id"],
                    "actor_name": selected["actor_name"],
                    "component_key": selected["component_key"],
                    "stance": selected["stance"],
                    "evidence_anchor_ids": [
                        item["anchor_id"] for item in evidence_by_claim[selected["claim_id"]]
                    ],
                }
            )

    stance_counts = Counter(claim["stance"] for claim in claims)
    component_counts = Counter(claim["component_key"] for claim in claims)
    claim_kind_counts = Counter(claim["claim_kind"] for claim in claims)
    actor_type_counts = Counter(
        (claim["entity_subtypes"][0] if claim["entity_subtypes"] else claim["actor_type"])
        for claim in {claim["claimant_id"]: claim for claim in claims}.values()
    )
    claims_per_actor = Counter(claim["claimant_id"] for claim in claims)
    evidence_counts = {claim_id: len(items) for claim_id, items in evidence_by_claim.items()}
    failed_checks = [check for check in checks if check["status"] == "fail"]
    return normalize_json_value(
        {
            "report_version": "0.1.0",
            "reform": reform,
            "automated_status": "pass" if not failed_checks else "fail",
            "human_review_status": "pending",
            "counts": {
                "components": len(components),
                "actors": len(actor_ids),
                "claims": len(claims),
                "claim_evidence_links": sum(evidence_counts.values()),
                "missing_actor_component_cells": len(missing_cells),
                "automated_checks": len(checks),
                "failed_checks": len(failed_checks),
            },
            "distributions": {
                "stances": dict(sorted(stance_counts.items())),
                "components": dict(sorted(component_counts.items())),
                "claim_kinds": dict(sorted(claim_kind_counts.items())),
                "actor_types": dict(sorted(actor_type_counts.items())),
                "claims_per_actor": {
                    actor_names[actor_id]: count
                    for actor_id, count in sorted(
                        claims_per_actor.items(), key=lambda item: actor_names[item[0]]
                    )
                },
                "evidence_anchors_per_claim": dict(sorted(Counter(evidence_counts.values()).items())),
            },
            "checks": checks,
            "missing_cells": missing_cells,
            "human_review_queues": {
                "stance_component_calibration_sample": calibration_sample,
                "multi_anchor_claims": [
                    {
                        "claim_id": claim_id,
                        "anchor_ids": [item["anchor_id"] for item in items],
                    }
                    for claim_id, items in sorted(evidence_by_claim.items())
                    if len(items) > 1
                ],
                "reason_to_anchor_review": [
                    {
                        "claim_id": claim["claim_id"],
                        "reason_count": len(claim["reasons"]),
                        "anchor_count": evidence_counts.get(claim["claim_id"], 0),
                    }
                    for claim in claims
                ],
            },
            "controls": {
                "silence": "A missing actor/component cell means no claim was encoded from the reviewed source; it is not opposition, neutrality, or absence of a view.",
                "calibration": "Automated checks do not decide whether stance wording or component assignment is substantively correct; the stratified sample requires human review.",
                "influence": "A submission or shared position does not establish coordination, adoption, implementation, or influence.",
                "joint_submissions": "A time-bounded joint_policy_submission arrangement is provenance for a jointly authored position, not a persistent institution; its joint_submitter event role replaces a redundant SUBMITS_TO edge.",
                "corrections": "A corrected claim receives a new canonical ID; the predecessor and its evidence remain stored with superseded status and an auditable correction link.",
            },
        }
    )


def _markdown_table(headers: list[str], rows: Iterable[Iterable[Any]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        values = [str(value).replace("|", "\\|").replace("\n", " ") for value in row]
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def render_corpus_qa_markdown(report: dict[str, Any], *, generated_at: str) -> str:
    counts = report["counts"]
    checks = report["checks"]
    lines = [
        "# Reform-position corpus QA",
        "",
        f"**Generated:** {generated_at}  ",
        f"**Reform:** {report['reform']['canonical_name']}  ",
        f"**Automated status:** {report['automated_status'].upper()}  ",
        f"**Human review:** {report['human_review_status'].upper()}",
        "",
        "## Outcome",
        "",
        f"The audit evaluated {counts['claims']} claims from {counts['actors']} actors across "
        f"{counts['components']} reform components and {counts['claim_evidence_links']} "
        f"claim-evidence links. {counts['failed_checks']} of {counts['automated_checks']} "
        "automated checks failed.",
        "",
        "Automated success establishes structural and provenance consistency only. Component assignment, stance calibration and whether every encoded reason is fully supported remain human judgments.",
        "",
        "## Automated checks",
        "",
        _markdown_table(
            ["Check", "Status", "Failures", "Expectation"],
            (
                (
                    check["title"],
                    check["status"].upper(),
                    check["failure_count"],
                    check["expectation"],
                )
                for check in checks
            ),
        ),
        "",
        "## Corpus distributions",
        "",
        "### Stances",
        "",
        _markdown_table(
            ["Stance", "Claims"], report["distributions"]["stances"].items()
        ),
        "",
        "### Components",
        "",
        _markdown_table(
            ["Component key", "Claims"], report["distributions"]["components"].items()
        ),
        "",
        "### Claims per actor",
        "",
        _markdown_table(
            ["Actor", "Claims"], report["distributions"]["claims_per_actor"].items()
        ),
        "",
        "## Missing actor/component cells",
        "",
        f"There are {counts['missing_actor_component_cells']} blank cells. Each means only that no component-level claim was encoded from the reviewed source.",
        "",
        _markdown_table(
            ["Actor", "Component", "Interpretation"],
            (
                (item["actor_name"], item["component_key"], item["meaning"])
                for item in report["missing_cells"]
            ),
        ),
        "",
        "## Human stance/component calibration sample",
        "",
        "The deterministic sample selects one claim for every observed stance within each component. A reviewer must inspect each cited source anchor without relying on the existing label.",
        "",
        _markdown_table(
            ["Claim ID", "Actor", "Component", "Current stance", "Anchor IDs"],
            (
                (
                    item["claim_id"],
                    item["actor_name"],
                    item["component_key"],
                    item["stance"],
                    ", ".join(item["evidence_anchor_ids"]),
                )
                for item in report["human_review_queues"]["stance_component_calibration_sample"]
            ),
        ),
        "",
        "## Remaining human gates",
        "",
        "1. Independently encode the blind source packet without inspecting canonical claims.",
        "2. Compare component presence, stance, claim granularity, reasons and evidence anchors.",
        "3. Adjudicate material disagreements and update the glossary, policy or schema when necessary.",
        "4. Do not mark the ontology-fidelity gate complete until the second coding and adjudication are recorded.",
        "",
        "## Interpretation controls",
        "",
        f"- {report['controls']['silence']}",
        f"- {report['controls']['calibration']}",
        f"- {report['controls']['influence']}",
        f"- {report['controls']['joint_submissions']}",
        f"- {report['controls']['corrections']}",
        "",
    ]
    failed = [check for check in checks if check["failure_count"]]
    if failed:
        lines.extend(["## Failure details", ""])
        for check in failed:
            lines.extend(
                [
                    f"### {check['title']}",
                    "",
                    "```json",
                    json.dumps(check["failures"], ensure_ascii=False, sort_keys=True, indent=2),
                    "```",
                    "",
                ]
            )
    return "\n".join(lines)


def write_corpus_qa(
    report: dict[str, Any],
    *,
    output_dir: Path,
    generated_at: str,
    basename: str = "reform-position-corpus-qa",
) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{basename}.json"
    markdown_path = output_dir / f"{basename}.md"
    json_path.write_text(
        json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    markdown_path.write_text(
        render_corpus_qa_markdown(report, generated_at=generated_at),
        encoding="utf-8",
    )
    return {"json_path": json_path, "markdown_path": markdown_path}
