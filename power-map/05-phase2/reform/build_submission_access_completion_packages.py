"""Build review-only packages for the two manually acquired 2026 submissions."""

from __future__ import annotations

import json
from pathlib import Path

from power_map.ids import claim_id_from_external, derived_event_id


ROOT = Path(__file__).resolve().parents[3]
PACKAGE_DIR = ROOT / "power-map" / "05-phase2" / "reform" / "source-packages"
BATCH_PATH = (
    ROOT
    / "power-map"
    / "05-phase2"
    / "reform"
    / "submission-position-access-completion.v0.1.0.json"
)
REFORM_EXTERNAL_IDS = [
    {"system": "treasury_consultation_id", "value": "c2026-763205"}
]


SOURCES = [
    {
        "slug": "asfa",
        "package_id": "asfa-performance-test-submission-2026",
        "title": "Submission to Treasury: Strengthening the Superannuation Performance Test",
        "catalog_source_id": "src-asfa-performance-test-submission-2026",
        "canonical_url": "https://www.superannuation.asn.au/wp-content/uploads/2026/06/202636_Treasury_Strengthening-the-Superannuation-Performance-Test-web-version.pdf",
        "published_at": "2026-06-19",
        "sha256": "771c0f5c08d12effb77a1af75d8ed8b1395b0ab080381fbc757e85777ac0a0a1",
        "organisation": "Association of Superannuation Funds of Australia",
        "actor_external_ids": [
            {"system": "official_website", "value": "https://www.superannuation.asn.au"}
        ],
        "entity": {
            "page": 2,
            "terms": [
                "Association of Superannuation Funds of Australia",
                "peak policy, research and advocacy body",
            ],
            "subtypes": ["industry_peak_body"],
            "aliases": [{"name": "ASFA", "alias_type": "acronym"}],
        },
        "event_date": "2026-06-19",
        "event_page": 2,
        "event_terms": [
            "Strengthening the Superannuation Performance Test",
            "pleased to provide this submission",
        ],
        "claims": [
            {
                "key": "emerging-alternative-assets",
                "component": "emerging_alternative_asset_benchmarks",
                "stance": "conditional",
                "statement": "Prefer Option 1.1 as an optional, narrowly defined CPI+X emerging-assets class with safeguards against gaming.",
                "reasons": [
                    "Reduce disincentives for assets poorly represented by existing indices",
                    "Keep trustee use optional",
                    "Balance new investment flexibility against gaming risk",
                ],
                "page": 3,
                "terms": [
                    "Option 1.1",
                    "preferred approach",
                    "new asset class should be optional",
                ],
                "locator": "PDF p. 3, summary of Option 1.1 position",
                "paraphrase": "ASFA prefers Option 1.1 subject to optional use and narrow eligibility safeguards.",
                "additional_anchors": [
                    {
                        "page": 5,
                        "terms": [
                            "would remove a disincentive to invest in eligible assets",
                            "Use of the new covered asset class should be optional",
                        ],
                        "locator": "PDF p. 5, Option 1.1 investment effects",
                        "paraphrase": "ASFA states that the category could remove an investment disincentive while remaining optional.",
                    }
                ],
            },
            {
                "key": "risk-adjusted-returns",
                "component": "risk_adjusted_returns",
                "stance": "opposes",
                "statement": "Do not prefer the simple reference portfolio approach because its volatility proxy and convergence incentives create material risks.",
                "reasons": [
                    "Standard deviation omits important asset-specific risks",
                    "Funds could converge toward a less-diversified reference portfolio",
                    "Portfolio concentration could create systemic risk",
                ],
                "page": 9,
                "terms": [
                    "source of systemic risk",
                    "sufficient concerns with the efficacy of an SRP approach",
                ],
                "locator": "PDF p. 9, Option 2 assessment",
                "paraphrase": "ASFA concludes that the proposed SRP raises sufficient efficacy and systemic-risk concerns.",
            },
            {
                "key": "routine-benchmark-review",
                "component": "routine_benchmark_review",
                "stance": "supports",
                "statement": "Support a three-to-five-year routine benchmark review overseen by APRA with independent technical input and prospective changes.",
                "reasons": [
                    "Keep benchmarks representative and investable",
                    "Review fee and tax assumptions",
                    "Permit timely updates through a flexible instrument",
                ],
                "page": 10,
                "terms": [
                    "A routine review of the benchmarks would facilitate this",
                    "three to five year review cycle",
                ],
                "locator": "PDF p. 10, Option 3 response",
                "paraphrase": "ASFA endorses a recurring APRA-led benchmark review with expert input.",
            },
            {
                "key": "externally-directed-products",
                "component": "externally_directed_product_coverage",
                "stance": "conditional",
                "statement": "Address platform-product design, pathway, tax and data issues before extending the test to diversified externally directed products.",
                "reasons": [
                    "Separately managed accounts can be member-customised",
                    "Investment pathways should be assessed separately",
                    "Test outcomes should not reflect reporting-data differences",
                ],
                "page": 12,
                "terms": [
                    "ahead of extending the test to externally directed products",
                    "Each pathway should be assessed separately",
                ],
                "locator": "PDF p. 12, Option 4 design response",
                "paraphrase": "ASFA conditions extension to EDPs on resolving specified platform-design issues.",
                "additional_anchors": [
                    {
                        "page": 13,
                        "terms": [
                            "Data availability presents an implementation challenge",
                            "rather data quality differences",
                        ],
                        "locator": "PDF p. 13, Option 4 implementation and data",
                        "paraphrase": "ASFA identifies standardized, timely data as an implementation condition for extending the test.",
                    }
                ],
            },
        ],
    },
    {
        "slug": "australiansuper",
        "package_id": "australiansuper-performance-test-submission-2026",
        "title": "AustralianSuper submission to Treasury's consultation on strengthening the superannuation performance test",
        "catalog_source_id": "src-australiansuper-performance-test-submission-2026",
        "canonical_url": "https://www.australiansuper.com/-/media/australian-super/files/about-us/policy-submissions/2026/submission-to-treasury---strengthening-the-superannuation-performance-test.pdf",
        "published_at": "2026-06-19",
        "sha256": "e4904f6bcf6598d101f82e5c0ef562189b60ed4e6db7f9029491b95c23deab26",
        "organisation": "AustralianSuper",
        "actor_external_ids": [
            {"system": "abn", "value": "65714394898"},
            {"system": "apra_rse_registration", "value": "R1001693"},
        ],
        "entity": None,
        "event_date": "2026-06-19",
        "event_page": 1,
        "event_terms": [
            "AustralianSuper submission to Treasury",
            "welcomes the opportunity to respond",
        ],
        "claims": [
            {
                "key": "emerging-alternative-assets",
                "component": "emerging_alternative_asset_benchmarks",
                "stance": "conditional",
                "statement": "Support further work on Option 1.1, but not unqualified support until the emerging-assets category is adequately defined.",
                "reasons": [
                    "A well-designed model could improve system-level outcomes",
                    "The current test is not a key constraint on AustralianSuper's own investment",
                    "Substantial asset-class design work remains",
                ],
                "page": 2,
                "terms": [
                    "Support further work",
                    "before we could offer unqualified support",
                ],
                "locator": "PDF p. 2, recommendations on Option 1.1",
                "paraphrase": "AustralianSuper supports further work but makes support conditional on resolving design questions.",
            },
            {
                "key": "risk-adjusted-returns",
                "component": "risk_adjusted_returns",
                "stance": "opposes",
                "statement": "Do not adopt the simple reference portfolio approach.",
                "reasons": [
                    "Could encourage portfolios to converge on the reference portfolio",
                    "Could discourage unlisted investment",
                    "Creates a systemic simultaneous-failure risk",
                ],
                "page": 2,
                "terms": [
                    "We do not support Option 2",
                    "introduces a systemic risk",
                ],
                "locator": "PDF p. 2, recommendations on Option 2",
                "paraphrase": "AustralianSuper explicitly opposes the proposed SRP model.",
                "additional_anchors": [
                    {
                        "page": 3,
                        "terms": [
                            "A period of listed outperformance could see many products fail",
                            "creates a systemic risk",
                        ],
                        "locator": "PDF p. 3, Option 2 systemic-risk analysis",
                        "paraphrase": "AustralianSuper explains how the SRP could cause simultaneous failures during listed-market outperformance.",
                    }
                ],
            },
            {
                "key": "routine-benchmark-review",
                "component": "routine_benchmark_review",
                "stance": "supports",
                "statement": "Support routine benchmark review as a flexible mechanism for keeping the regime fit for purpose.",
                "reasons": [
                    "Improve the regime's flexibility",
                    "Keep benchmarks representative of investible asset classes",
                    "Enable prospective updates with adequate notice",
                ],
                "page": 2,
                "terms": [
                    "We support Option 3",
                    "sensible improvement",
                ],
                "locator": "PDF p. 2, recommendations on Option 3",
                "paraphrase": "AustralianSuper explicitly supports routine benchmark review.",
                "additional_anchors": [
                    {
                        "page": 4,
                        "terms": [
                            "routine review of the benchmarks",
                            "best available representation of the investible universe",
                        ],
                        "locator": "PDF p. 4, Option 3 benchmark-representation rationale",
                        "paraphrase": "AustralianSuper says routine review should keep benchmarks representative of each investible asset class.",
                    },
                    {
                        "page": 5,
                        "terms": [
                            "apply prospectively with adequate notice periods",
                            "more flexible mechanism may be more appropriate",
                        ],
                        "locator": "PDF p. 5, Option 3 implementation mechanism",
                        "paraphrase": "AustralianSuper calls for prospective updates, adequate notice and a more flexible benchmark-setting mechanism.",
                    },
                ],
            },
            {
                "key": "externally-directed-products",
                "component": "externally_directed_product_coverage",
                "stance": "supports",
                "statement": "Support extending the test to externally directed products because trustees are accountable for everything they offer.",
                "reasons": [
                    "Close a growing consumer-protection gap",
                    "Create incentives for competitive platform fees",
                    "Require timely and verifiable performance data",
                ],
                "page": 5,
                "terms": [
                    "We support extending the test to externally directed products",
                    "Trustees are accountable for everything they offer",
                ],
                "locator": "PDF p. 5, recommendations on Option 4",
                "paraphrase": "AustralianSuper explicitly supports extending the test to EDPs.",
                "additional_anchors": [
                    {
                        "page": 6,
                        "terms": [
                            "administration fees are competitive",
                            "timely and verifiable performance data",
                        ],
                        "locator": "PDF p. 6, Option 4 fee and data governance",
                        "paraphrase": "AustralianSuper links extension to competitive platform fees and timely, verifiable performance data.",
                    }
                ],
            },
        ],
    },
]


def anchor(page: int, locator: str, terms: list[str], paraphrase: str) -> dict:
    return {
        "pdf_page": page,
        "locator": locator,
        "required_terms": terms,
        "paraphrase": paraphrase,
    }


def external_ids(source: dict, *, role: str | None = None) -> list[dict]:
    return [
        {**item, **({"role": role} if role else {})}
        for item in source["actor_external_ids"]
    ]


def build_records(source: dict) -> list[dict]:
    event_key = f"submission:{source['slug']}:performance-test-2026"
    event_id = derived_event_id(source["package_id"], event_key)
    records: list[dict] = []
    if source["entity"]:
        entity = source["entity"]
        records.append(
            {
                "source_external_key": f"organisation:{source['slug']}",
                "proposed_record_type": "entity",
                "source_anchor": anchor(
                    entity["page"],
                    f"PDF p. {entity['page']}, institutional identification",
                    entity["terms"],
                    f"The submission identifies {source['organisation']} as its institutional author.",
                ),
                "payload": {
                    "entity_type": "organisation",
                    "entity_subtypes": entity["subtypes"],
                    "canonical_name": source["organisation"],
                    "aliases": [
                        {
                            "name": item["name"],
                            "alias_type": item["alias_type"],
                            "valid_from": None,
                            "valid_to": None,
                        }
                        for item in entity["aliases"]
                    ],
                    "external_ids": [
                        {**item, "valid_from": None, "valid_to": None}
                        for item in source["actor_external_ids"]
                    ],
                    "jurisdictions": ["AU-COMMONWEALTH"],
                    "tags": ["CAP", "CONS", "INFO"],
                    "status": "current",
                    "valid_from": None,
                    "valid_to": None,
                },
            }
        )

    event_anchor = anchor(
        source["event_page"],
        f"PDF p. {source['event_page']}, title and opening",
        source["event_terms"],
        f"{source['organisation']} identifies the document as a response to the Treasury consultation.",
    )
    records.extend(
        [
            {
                "source_external_key": event_key,
                "proposed_record_type": "event",
                "source_anchor": event_anchor,
                "payload": {
                    "event_id": event_id,
                    "event_type": "submission_made",
                    "name": f"{source['organisation']} submission on the 2026 performance-test consultation",
                    "description": "Public institutional submission responding to Treasury's 2026 performance-test options.",
                    "event_date": source["event_date"],
                    "event_end_date": None,
                    "date_precision": "day",
                    "decision_stage": "consultation",
                    "participant_external_ids": external_ids(source, role="submitter"),
                    "reform_external_ids": REFORM_EXTERNAL_IDS,
                    "jurisdictions": ["AU-COMMONWEALTH"],
                    "outcome_status": "completed",
                    "confidence": "high",
                    "attributes": {"document_sha256": source["sha256"]},
                },
            },
            {
                "source_external_key": f"relationship:{source['slug']}:submits-to:c2026-763205",
                "proposed_record_type": "relationship",
                "source_anchor": event_anchor,
                "payload": {
                    "subject_external_ids": external_ids(source),
                    "predicate": "SUBMITS_TO",
                    "object_external_ids": REFORM_EXTERNAL_IDS,
                    "valid_from": source["event_date"],
                    "valid_to": None,
                    "jurisdictions": ["AU-COMMONWEALTH"],
                    "reform_external_ids": REFORM_EXTERNAL_IDS,
                    "assertion_type": "declared",
                    "confidence": "high",
                    "resistance_channels": ["CONSULTATIVE"],
                    "decision_stages": ["consultation"],
                    "qualifiers": {"document": "public submission"},
                    "basis_event_ids": [event_id],
                },
            },
        ]
    )
    for claim in source["claims"]:
        claim_key = f"claim:{source['slug']}:{claim['key']}"
        claim_anchors = [
            anchor(
                claim["page"],
                claim["locator"],
                claim["terms"],
                claim["paraphrase"],
            )
        ]
        claim_anchors.extend(
            anchor(
                item["page"],
                item["locator"],
                item["terms"],
                item["paraphrase"],
            )
            for item in claim.get("additional_anchors", [])
        )
        proposal = {
            "source_external_key": claim_key,
            "proposed_record_type": "claim",
            "payload": {
                "claim_id": claim_id_from_external(source["package_id"], claim_key),
                "claimant_external_ids": external_ids(source),
                "reform_external_ids": REFORM_EXTERNAL_IDS,
                "component_key": claim["component"],
                "submission_event_id": event_id,
                "claim_kind": "position",
                "stance": claim["stance"],
                "statement": claim["statement"],
                "reasons": claim["reasons"],
                "valid_from": source["event_date"],
                "valid_to": None,
                "assertion_type": "declared",
                "confidence": "high",
            },
        }
        if len(claim_anchors) == 1:
            proposal["source_anchor"] = claim_anchors[0]
        else:
            proposal["source_anchors"] = claim_anchors
        records.append(proposal)
    return records


def main() -> None:
    PACKAGE_DIR.mkdir(parents=True, exist_ok=True)
    totals = {"sources": len(SOURCES), "entity": 0, "event": 0, "relationship": 0, "claim": 0}
    batch_sources = []
    for source in SOURCES:
        records = build_records(source)
        package = {
            "package_version": "0.1.0",
            "package_id": source["package_id"],
            "title": source["title"],
            "catalog_source_id": source["catalog_source_id"],
            "canonical_url": source["canonical_url"],
            "source_type": "consultation_submission",
            "published_at": source["published_at"],
            "expected_sha256": source["sha256"],
            "records": records,
        }
        package_path = PACKAGE_DIR / f"{source['package_id']}.package.json"
        package_path.write_text(
            json.dumps(package, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        counts = {
            kind: sum(record["proposed_record_type"] == kind for record in records)
            for kind in ("entity", "event", "relationship", "claim")
        }
        for kind, count in counts.items():
            totals[kind] += count
        batch_sources.append(
            {
                "package_id": source["package_id"],
                "package_path": f"power-map/05-phase2/reform/source-packages/{package_path.name}",
                "catalog_source_id": source["catalog_source_id"],
                "sha256": source["sha256"],
                "expected_records": counts,
            }
        )

    batch = {
        "batch_manifest_version": "0.1.0",
        "batch_id": "performance-test-submission-position-access-completion-2026-09-16",
        "snapshot_date": "2026-09-16",
        "reform_external_id": REFORM_EXTERNAL_IDS[0],
        "component_manifest": "power-map/05-phase2/reform/performance-test-components-2026.json",
        "coverage": {
            "kind": "manual_access_completion_public_submission_batch",
            "is_complete_submission_universe": False,
            "selection_rule": "Official institutional PDFs manually downloaded by the user after automated acquisition was access-blocked.",
            "non_inference": "This completion batch resolves two acquisition exceptions only; it does not make the public-source register a complete submission universe.",
        },
        "review_order": ["entity", "event", "relationship", "claim"],
        "sources": batch_sources,
        "expected_totals": totals,
    }
    BATCH_PATH.write_text(
        json.dumps(batch, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
