"""Build the hash-locked, review-only 2026 submission expansion packages."""

from __future__ import annotations

import json
from pathlib import Path

from power_map.ids import claim_id_from_external, derived_event_id


ROOT = Path(__file__).resolve().parents[3]
PACKAGE_DIR = ROOT / "power-map" / "05-phase2" / "reform" / "source-packages"
BATCH_PATH = ROOT / "power-map" / "05-phase2" / "reform" / "submission-position-expansion.v0.1.0.json"

REFORM_EXTERNAL_IDS = [
    {"system": "treasury_consultation_id", "value": "c2026-763205"}
]

SOURCES = [
    {
        "slug": "aic",
        "package_id": "aic-performance-test-submission-2026",
        "title": "Submission: Consultation on Strengthening the Superannuation Performance Test",
        "catalog_source_id": "src-aic-performance-test-submission-2026",
        "canonical_url": "https://investmentcouncil.com.au/Common/Uploaded%20files/Smart%20Suite/Smart%20Library/50d15502-515f-4fab-9a1d-608fe6f44a96/Strengthening%20the%20Superannuation%20Performance%20Test%20-%20June%202026.pdf",
        "published_at": "2026-06-19",
        "sha256": "3db157900c0a0c60aea7cc675750632de14d1a485be61e8557709732aabc0c51",
        "organisation": "Australian Investment Council",
        "website": "https://investmentcouncil.com.au",
        "subtypes": ["industry_peak_body"],
        "aliases": [{"name": "AIC", "alias_type": "acronym"}],
        "event_date": "2026-06-19",
        "entity_page": 2,
        "entity_terms": ["Australian Investment Council", "national peak body for private capital investment"],
        "event_terms": ["Strengthening the superannuation performance test consultation", "welcomes the opportunity"],
        "claims": [
            {
                "key": "emerging-alternative-assets",
                "component": "emerging_alternative_asset_benchmarks",
                "stance": "conditional",
                "statement": "Prefer Option 1.1, a CPI+X emerging covered asset class, subject to careful calibration and design.",
                "reasons": ["Broadest consulted-member support", "Potential to unlock PEVC investment", "Lower implementation risk than the alternatives considered"],
                "page": 3,
                "terms": ["held the broadest support", "workable alternative to listed passive indices"],
                "locator": "PDF p. 3, executive summary and recommendations",
                "paraphrase": "The Council reports broad support for a carefully designed Option 1.1 CPI+X benchmark.",
            },
            {
                "key": "risk-adjusted-returns",
                "component": "risk_adjusted_returns",
                "stance": "opposes",
                "statement": "Do not prefer the proposed SRP option; most consulted members expected major complexity and cost for limited benefit.",
                "reasons": ["Large implementation change", "Possible additional benchmark hugging", "Costs and risks ultimately borne by members"],
                "page": 4,
                "terms": ["Only one PEVC superannuation portfolio manager", "the majority felt it would be a big change"],
                "locator": "PDF p. 4, Option 2 discussion",
                "paraphrase": "The Council records predominantly negative member feedback on the proposed SRP approach.",
            },
        ],
    },
    {
        "slug": "asfi",
        "package_id": "asfi-performance-test-submission-2026",
        "title": "ASFI Submission on Your Future Your Super Performance Test",
        "catalog_source_id": "src-asfi-performance-test-submission-2026",
        "canonical_url": "https://www.asfi.org.au/s/ASFI-Submission_YFYS-Superannuation-Performance-Test_Jun26.pdf",
        "published_at": "2026-06-19",
        "sha256": "330fb5fac81b8ebfc722784a830b067c8f20cb9255148a38bc798ae6d0aadc6a",
        "organisation": "Australian Sustainable Finance Institute",
        "website": "https://www.asfi.org.au",
        "subtypes": ["industry_peak_body"],
        "aliases": [{"name": "ASFI", "alias_type": "acronym"}],
        "event_date": "2026-06-19",
        "entity_page": 1,
        "entity_terms": ["Australian Sustainable Finance Institute", "ASFI"],
        "event_terms": ["ASFI Submission on Your Future Your Super Performance Test", "welcomes the opportunity"],
        "claims": [
            {
                "key": "emerging-alternative-assets",
                "component": "emerging_alternative_asset_benchmarks",
                "stance": "supports",
                "statement": "Support Option 1.1 with a reasonably low CPI+ target and clearly defined eligible assets.",
                "reasons": ["Reduce barriers for under-represented assets", "Accommodate long-horizon opportunities", "Prefer a new category to modifying Alternatives"],
                "page": 1,
                "terms": ["ASFI supports Option 1.1", "CPI + target should be reasonably low"],
                "locator": "PDF p. 1, summary of positions, Option 1",
                "paraphrase": "ASFI supports a new emerging covered assets class with design safeguards.",
            },
            {
                "key": "risk-adjusted-returns",
                "component": "risk_adjusted_returns",
                "stance": "conditional",
                "statement": "Do not prioritise an SRP transition; pursue targeted reforms now and require modelling and further consultation if SRP work continues.",
                "reasons": ["Risk of portfolio-level herding", "Substantial transition burden", "Insufficient evidence about behavioural effects"],
                "page": 2,
                "terms": ["ASFI recognises strengths", "does not consider this to be a priority reform"],
                "locator": "PDF p. 2, summary of positions, Option 2",
                "paraphrase": "ASFI recognises strengths in the SRP but does not prioritise it and calls for further modelling.",
            },
            {
                "key": "routine-benchmark-review",
                "component": "routine_benchmark_review",
                "stance": "supports",
                "statement": "Support APRA-led benchmark reviews every three to five years and moving benchmark specifications into an APRA instrument.",
                "reasons": ["Keep benchmarks fit for purpose", "Address undesirable market behaviour", "Permit timely technical updates"],
                "page": 2,
                "terms": ["ASFI supports a routine review", "conducted by APRA every 3-5 years"],
                "locator": "PDF p. 2, summary of positions, Option 3",
                "paraphrase": "ASFI supports routine APRA review on a three-to-five-year cadence.",
            },
            {
                "key": "externally-directed-products",
                "component": "externally_directed_product_coverage",
                "stance": "conditional",
                "statement": "If the test is extended to externally directed products, require mandate-appropriate benchmarks and make the emerging-assets benchmark available to them.",
                "reasons": ["Broad indices may not reflect specialised mandates", "Avoid discouraging climate and social-impact products", "Preserve meaningful performance assessment"],
                "page": 11,
                "terms": ["If the test is extended to externally directed products", "appropriate benchmarks are available"],
                "locator": "PDF p. 11, Option 4 response",
                "paraphrase": "ASFI makes extension conditional on benchmarks appropriate to product mandates.",
            },
        ],
    },
    {
        "slug": "ceig",
        "package_id": "ceig-performance-test-submission-2026",
        "title": "Response to the Consultation Paper: Strengthening the Superannuation Performance Test",
        "catalog_source_id": "src-ceig-performance-test-submission-2026",
        "canonical_url": "https://www.ceig.org.au/strengthening-the-superannuation-performance-test/",
        "published_at": "2026-06-19",
        "sha256": "62475db620551dccaa5cb0aa3c6ed52e62bbe6ab715ab2543ad01a46bad25f58",
        "organisation": "Clean Energy Investor Group",
        "website": "https://www.ceig.org.au",
        "subtypes": ["industry_peak_body"],
        "aliases": [{"name": "CEIG", "alias_type": "acronym"}],
        "event_date": "2026-06-19",
        "entity_page": 1,
        "entity_terms": ["Clean Energy Investor Group", "CEIG"],
        "event_terms": ["Strengthening the Superannuation Performance Test", "welcomes the opportunity"],
        "claims": [
            {
                "key": "emerging-alternative-assets",
                "component": "emerging_alternative_asset_benchmarks",
                "stance": "supports",
                "statement": "Prefer Option 1.1 with renewable generation and enabling technologies in scope, while also supporting a better-tailored Option 1.2 benchmark.",
                "reasons": ["Current infrastructure benchmark is poorly aligned", "Renewable cash flows fit CPI+X", "Reduce tracking error unrelated to investment quality"],
                "page": 2,
                "terms": ["CEIG’s first preference", "progress Option 1.1"],
                "locator": "PDF p. 2, benchmark options",
                "paraphrase": "CEIG prefers Option 1.1 and conditionally supports Option 1.2 as an alternative or complement.",
            },
            {
                "key": "risk-adjusted-returns",
                "component": "risk_adjusted_returns",
                "stance": "conditional",
                "statement": "Develop Option 2 only alongside, not instead of, targeted benchmark-composition and lookback reforms.",
                "reasons": ["Potential to reduce reliance on asset-class benchmarks", "Unlisted-asset volatility may distort comparisons", "Targeted reforms appear faster and lower-risk"],
                "page": 5,
                "terms": ["CEIG sees some merit in Option 2", "alongside, not instead of"],
                "locator": "PDF p. 5, assessing risk-adjusted returns",
                "paraphrase": "CEIG sees merit in Option 2 but subordinates it to targeted benchmark and lookback reform.",
            },
            {
                "key": "routine-benchmark-review",
                "component": "routine_benchmark_review",
                "stance": "conditional",
                "statement": "Establish a three-to-five-year benchmark review informed by industry and investors, but not as a stand-alone reform.",
                "reasons": ["New energy-transition indices are emerging", "Benchmarks must reflect maturing sectors", "A flexible instrument enables timely updates"],
                "page": 6,
                "terms": ["CEIG sees merit in Option 3", "routine review of the benchmarks every three to five years"],
                "locator": "PDF p. 6, routine review of benchmarks",
                "paraphrase": "CEIG conditionally supports a recurring review process as part of a broader reform package.",
            },
        ],
    },
    {
        "slug": "cfa-australia",
        "package_id": "cfa-australia-performance-test-submission-2026",
        "title": "Treasury Consultation Paper: Strengthening the Superannuation Performance Test",
        "catalog_source_id": "src-cfa-australia-performance-test-submission-2026",
        "canonical_url": "https://cfas.org.au/wp-content/uploads/2026/07/CFASA-Treasury-Submission-Strengthening-the-superannuation-performance-test.pdf",
        "published_at": None,
        "sha256": "fd16b342185dd9e20a29ba4efe1d37ca219fb04933311599171d916db7b76b4f",
        "organisation": "CFA Society Australia",
        "website": "https://cfas.org.au",
        "subtypes": ["professional_body"],
        "aliases": [{"name": "CFASA", "alias_type": "acronym"}],
        "event_date": None,
        "entity_page": 1,
        "entity_terms": ["CFA Society Australia", "CFA Institute"],
        "event_terms": ["Strengthening the Superannuation Performance Test", "welcomes the opportunity"],
        "claims": [
            {
                "key": "emerging-alternative-assets",
                "component": "emerging_alternative_asset_benchmarks",
                "stance": "supports",
                "statement": "Improve the existing Alternatives covered asset class rather than introduce a CPI+X benchmark.",
                "reasons": ["Use mandate-relevant benchmarks", "Address involuntary tracking error", "Avoid a non-investable absolute-return hurdle"],
                "page": 5,
                "terms": ["supports improving the Alternatives covered-asset class", "over the introduction of a CPI + X benchmark"],
                "locator": "PDF p. 5, Option 1.2 response",
                "paraphrase": "CFA Society Australia prefers reforming the Alternatives category to Option 1.1.",
            },
            {
                "key": "risk-adjusted-returns",
                "component": "risk_adjusted_returns",
                "stance": "conditional",
                "statement": "A simple reference portfolio could improve risk-adjusted evaluation, but only with broader risk measures and empirical calibration.",
                "reasons": ["Current test overlooks differences in risk", "Volatility alone is incomplete", "The failure buffer requires empirical modelling"],
                "page": 7,
                "terms": ["would be a step toward better risk-adjusted performance evaluation", "other considerations"],
                "locator": "PDF p. 7, Option 2 response",
                "paraphrase": "CFA Society Australia conditionally supports a reference-portfolio direction with material design qualifications.",
            },
            {
                "key": "routine-benchmark-review",
                "component": "routine_benchmark_review",
                "stance": "supports",
                "statement": "Support a structured, transparent and predictable routine benchmark review with prospective changes and independent technical input.",
                "reasons": ["Markets and mandates evolve", "Avoid ad hoc adjustments", "Provide certainty and notice to trustees"],
                "page": 8,
                "terms": ["supports a routine benchmark review", "structured, transparent, and predictable process"],
                "locator": "PDF p. 8, Option 3 response",
                "paraphrase": "CFA Society Australia supports a formal, prospective review cycle.",
            },
            {
                "key": "externally-directed-products",
                "component": "externally_directed_product_coverage",
                "stance": "opposes",
                "statement": "Do not extend the mechanistic pass/fail test to additional products; use standardised performance disclosure instead.",
                "reasons": ["Limited trustee control over some outcomes", "Implementation difficulty across diverse products", "GIPS-style disclosure can provide comparability"],
                "page": 9,
                "terms": ["Rather than extending the test to additional products", "recommend that the regulator"],
                "locator": "PDF p. 9, Option 4 response",
                "paraphrase": "CFA Society Australia recommends disclosure rather than extending the test beyond its current scope.",
            },
        ],
    },
    {
        "slug": "conexus",
        "package_id": "conexus-performance-test-submission-2026",
        "title": "Treasury consultation: Strengthening the superannuation performance test",
        "catalog_source_id": "src-conexus-performance-test-submission-2026",
        "canonical_url": "https://theconexusinstitute.org.au/wp-content/uploads/2026/06/Strengthening-the-superannuation-performance-test-Conexus-Institute-sunbmission-26-June-2026-FINAL-updated.pdf",
        "published_at": "2026-06-26",
        "sha256": "55d58ca6b6929e872de665218539ab954f49d73f82f27c390d502a6d2c1c4d36",
        "organisation": "The Conexus Institute",
        "website": "https://theconexusinstitute.org.au",
        "subtypes": ["research_institute"],
        "aliases": [],
        "event_date": "2026-06-26",
        "entity_page": 1,
        "entity_terms": ["The Conexus Institute is an independent", "research institution focused on"],
        "event_terms": ["Strengthening the superannuation performance test", "Submission by The Conexus Institute"],
        "claims": [
            {
                "key": "emerging-alternative-assets",
                "component": "emerging_alternative_asset_benchmarks",
                "stance": "conditional",
                "statement": "Do not oppose either Option 1.1 or 1.2, but expect only modest effects on emerging and alternative investment.",
                "reasons": ["Either option may add flexibility", "Other constraints on investment persist", "The two approaches carry different design trade-offs"],
                "page": 2,
                "terms": ["We are not against either", "we doubt either would spur"],
                "locator": "PDF p. 2, main recommendation 2",
                "paraphrase": "Conexus is conditionally open to Option 1 while doubting its likely investment impact.",
            },
            {
                "key": "risk-adjusted-returns",
                "component": "risk_adjusted_returns",
                "stance": "conditional",
                "statement": "Assess risk-adjusted returns only within a multi-metric regime; do not replace the test with a single SRP metric.",
                "reasons": ["Single metrics create new unintended consequences", "Reference-portfolio design is highly consequential", "A multi-metric test better accommodates multiple risk measures"],
                "page": 2,
                "terms": ["support the intent", "recommend against moving to a metric based solely"],
                "locator": "PDF p. 2, main recommendation 3",
                "paraphrase": "Conexus supports the intent of risk adjustment but rejects a single SRP metric.",
            },
            {
                "key": "routine-benchmark-review",
                "component": "routine_benchmark_review",
                "stance": "supports",
                "statement": "Support routine benchmark review conducted by a body structurally independent from politics and the superannuation industry.",
                "reasons": ["Address evident index shortcomings", "Keep the test aligned with evolving practice", "Reduce politicisation"],
                "page": 2,
                "terms": ["We support the proposal to establish", "structurally independent"],
                "locator": "PDF p. 2, main recommendation 4",
                "paraphrase": "Conexus supports independent routine review of the benchmarks.",
            },
            {
                "key": "externally-directed-products",
                "component": "externally_directed_product_coverage",
                "stance": "conditional",
                "statement": "Treat extension to externally directed products cautiously: a case exists, but it is not sufficiently compelling for an affirmative recommendation.",
                "reasons": ["Existing research and governance mechanisms already provide scrutiny", "Product mandates may fit the current test poorly", "Testing could impose costs and disrupt consumer portfolios"],
                "page": 2,
                "terms": ["Here we are hesitant to make strong recommendations", "are equivocal over testing EDPs"],
                "locator": "PDF p. 2, main recommendation 5",
                "paraphrase": "Conexus records an equivocal position on extending the test to EDPs.",
            },
        ],
    },
    {
        "slug": "rest",
        "package_id": "rest-performance-test-submission-2026",
        "title": "Rest Submission: Strengthening the Superannuation Performance Test",
        "catalog_source_id": "src-rest-performance-test-submission-2026",
        "canonical_url": "https://rest.com.au/rest_web/media/documents/media-centre/rest-submission-strengthening-the-superannuation-performance-test-june-2026.pdf",
        "published_at": None,
        "sha256": "3bc8302a1ff679df045860f885539b5685c5cf295ee8977ba67a57978621b075",
        "organisation": "Rest Super",
        "website": "https://rest.com.au",
        "subtypes": ["superannuation_fund"],
        "aliases": [{"name": "Rest", "alias_type": "short_name"}],
        "event_date": None,
        "entity_page": 1,
        "entity_terms": ["Rest Super", "one of Australia’s largest superannuation funds"],
        "event_terms": ["Strengthening the Superannuation Performance Test", "welcomes the opportunity"],
        "claims": [
            {
                "key": "emerging-alternative-assets",
                "component": "emerging_alternative_asset_benchmarks",
                "stance": "supports",
                "statement": "Support Option 1.1 as an optional CPI+X emerging-assets class coupled with routine benchmark review.",
                "reasons": ["Reduce tracking error unrelated to investment skill", "Enable long-term investment flexibility", "Accommodate assets poorly represented by current indices"],
                "page": 4,
                "terms": ["Rest supports Option 1.1", "practical and commonsense way"],
                "locator": "PDF p. 4, Option 1.1 response",
                "paraphrase": "Rest supports an optional CPI+X emerging-assets category linked to Option 3.",
            },
            {
                "key": "risk-adjusted-returns",
                "component": "risk_adjusted_returns",
                "stance": "opposes",
                "statement": "Strongly oppose the proposed single-metric SRP assessment of risk-adjusted returns.",
                "reasons": ["Volatility is an inadequate risk proxy", "Could drive strategic-allocation benchmark hugging", "May penalise unlisted and sustainability-focused investments"],
                "page": 6,
                "terms": ["Rest strongly does not support Option 2", "Simple Reference Portfolio"],
                "locator": "PDF p. 6, Option 2 response",
                "paraphrase": "Rest explicitly rejects the proposed SRP-based single metric.",
            },
            {
                "key": "routine-benchmark-review",
                "component": "routine_benchmark_review",
                "stance": "supports",
                "statement": "Support routine reviews every three to five years by an independent expert panel convened by APRA.",
                "reasons": ["Benchmarks should evolve with markets", "Formal review avoids set-and-forget design", "Independent expertise supports credibility"],
                "page": 8,
                "terms": ["Rest supports Option 3", "practical and commonsense way"],
                "locator": "PDF p. 8, Option 3 response",
                "paraphrase": "Rest supports formal recurring benchmark review overseen through APRA.",
            },
            {
                "key": "externally-directed-products",
                "component": "externally_directed_product_coverage",
                "stance": "supports",
                "statement": "Strongly support extending the performance test to externally directed accumulation products.",
                "reasons": ["Provide consistent member protection", "Increase platform-trustee accountability", "Address gaps exposed by recent managed-investment failures"],
                "page": 10,
                "terms": ["Rest strongly supports extending", "externally directed accumulation products"],
                "locator": "PDF p. 10, Option 4 response",
                "paraphrase": "Rest explicitly supports applying the test to externally directed accumulation products.",
            },
        ],
    },
    {
        "slug": "riaa",
        "package_id": "riaa-performance-test-submission-2026",
        "title": "RIAA Submission: Strengthening the superannuation performance test",
        "catalog_source_id": "src-riaa-performance-test-submission-2026",
        "canonical_url": "https://cdn.prod.website-files.com/67a17dcc2362afe3723b9c97/6a39e489536154d2e1e95b90_RIAA%20Submission_Performance%20Test%202026%20Proposed%20Reforms.pdf",
        "published_at": "2026-06-19",
        "sha256": "12e4ab8acfe97927339672a823028aa70f0b0013d91d8584e8acff634951a36b",
        "organisation": "Responsible Investment Association Australasia",
        "website": "https://www.responsibleinvestment.org",
        "subtypes": ["industry_peak_body"],
        "aliases": [{"name": "RIAA", "alias_type": "acronym"}],
        "event_date": "2026-06-19",
        "entity_page": 1,
        "entity_terms": ["Responsible Investment Association Australasia", "RIAA"],
        "event_terms": ["Strengthening the superannuation performance test", "thanks the Australian Treasury"],
        "claims": [
            {
                "key": "emerging-alternative-assets",
                "component": "emerging_alternative_asset_benchmarks",
                "stance": "conditional",
                "statement": "Prefer an Option 1.1 CPI+X benchmark where no suitable index exists, with strong safeguards and broader reform.",
                "reasons": ["Reduce disincentives for long-horizon assets", "Align with existing CPI+X practice", "Guard against misuse and oversimplification"],
                "page": 9,
                "terms": ["overwhelming majority", "supported the use of a CPI + X benchmark"],
                "locator": "PDF p. 9, Option 1.1 response",
                "paraphrase": "RIAA reports strong member preference for CPI+X, subject to safeguards.",
            },
            {
                "key": "risk-adjusted-returns",
                "component": "risk_adjusted_returns",
                "stance": "opposes",
                "statement": "Do not adopt Option 2 as the primary test; consider any reference portfolio only as a supplementary metric after further work.",
                "reasons": ["Almost all member feedback was negative", "May worsen herding and procyclicality", "Volatility is an insufficient risk proxy"],
                "page": 13,
                "terms": ["Almost all RIAA member feedback did not support Option 2", "introduces new risks and complexity"],
                "locator": "PDF p. 13, Option 2 response",
                "paraphrase": "RIAA records near-unanimous member opposition to Option 2 as proposed.",
            },
            {
                "key": "routine-benchmark-review",
                "component": "routine_benchmark_review",
                "stance": "supports",
                "statement": "Support periodic benchmark review through a flexible regulator-administered instrument and independent expert input.",
                "reasons": ["Keep benchmarks fit for purpose", "Reduce inflexibility and politicisation", "Respond to new markets and indices"],
                "page": 15,
                "terms": ["generally supportive of Option 3", "broad support for routine and periodic review"],
                "locator": "PDF p. 15, Option 3 response",
                "paraphrase": "RIAA reports broad member support for routine benchmark review.",
            },
            {
                "key": "externally-directed-products",
                "component": "externally_directed_product_coverage",
                "stance": "conditional",
                "statement": "Support extending the test to externally directed accumulation products, subject to product diversity and implementation safeguards.",
                "reasons": ["Promote consistent member protection", "Avoid inappropriate uniform treatment", "Preserve specialised product diversity"],
                "page": 17,
                "terms": ["generally supportive of expanding the scope", "externally directed accumulation products"],
                "locator": "PDF p. 17, Option 4 response",
                "paraphrase": "RIAA reports qualified member support for extending the test to externally directed products.",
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


def build_records(source: dict) -> list[dict]:
    event_key = f"submission:{source['slug']}:performance-test-2026"
    event_id = derived_event_id(source["package_id"], event_key)
    date_precision = "day" if source["event_date"] else "unknown"
    aliases = [
        {"name": item["name"], "alias_type": item["alias_type"], "valid_from": None, "valid_to": None}
        for item in source["aliases"]
    ]
    records = [
        {
            "source_external_key": f"organisation:{source['slug']}",
            "proposed_record_type": "entity",
            "source_anchor": anchor(
                source["entity_page"],
                f"PDF p. {source['entity_page']}, institutional identification",
                source["entity_terms"],
                f"The submission identifies {source['organisation']} as its institutional author.",
            ),
            "payload": {
                "entity_type": "organisation",
                "entity_subtypes": source["subtypes"],
                "canonical_name": source["organisation"],
                "aliases": aliases,
                "external_ids": [
                    {"system": "official_website", "value": source["website"], "valid_from": None, "valid_to": None}
                ],
                "jurisdictions": ["AU-COMMONWEALTH"],
                "tags": ["CAP", "CONS", "INFO"],
                "status": "current",
                "valid_from": None,
                "valid_to": None,
            },
        },
        {
            "source_external_key": event_key,
            "proposed_record_type": "event",
            "source_anchor": anchor(
                source["entity_page"],
                f"PDF p. {source['entity_page']}, title and opening",
                source["event_terms"],
                f"{source['organisation']} identifies the document as a response to the Treasury consultation.",
            ),
            "payload": {
                "event_id": event_id,
                "event_type": "submission_made",
                "name": f"{source['organisation']} submission on the 2026 performance-test consultation",
                "description": "Public institutional submission responding to Treasury's 2026 performance-test options.",
                "event_date": source["event_date"],
                "event_end_date": None,
                "date_precision": date_precision,
                "decision_stage": "consultation",
                "participant_external_ids": [
                    {"system": "official_website", "value": source["website"], "role": "submitter"}
                ],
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
            "source_anchor": anchor(
                source["entity_page"],
                f"PDF p. {source['entity_page']}, title and opening",
                source["event_terms"],
                f"{source['organisation']} declares that the document responds to the Treasury consultation.",
            ),
            "payload": {
                "subject_external_ids": [{"system": "official_website", "value": source["website"]}],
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
    for claim in source["claims"]:
        claim_key = f"claim:{source['slug']}:{claim['key']}"
        records.append(
            {
                "source_external_key": claim_key,
                "proposed_record_type": "claim",
                "source_anchor": anchor(claim["page"], claim["locator"], claim["terms"], claim["paraphrase"]),
                "payload": {
                    "claim_id": claim_id_from_external(source["package_id"], claim_key),
                    "claimant_external_ids": [{"system": "official_website", "value": source["website"]}],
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
        )
    return records


def main() -> None:
    PACKAGE_DIR.mkdir(parents=True, exist_ok=True)
    batch_sources = []
    totals = {"sources": len(SOURCES), "entity": 0, "event": 0, "relationship": 0, "claim": 0}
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
        package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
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
        "batch_id": "performance-test-submission-position-expansion-2026-09-16",
        "snapshot_date": "2026-09-16",
        "reform_external_id": REFORM_EXTERNAL_IDS[0],
        "component_manifest": "power-map/05-phase2/reform/performance-test-components-2026.json",
        "coverage": {
            "kind": "discovery_led_public_expansion_batch",
            "is_complete_submission_universe": False,
            "selection_rule": "Hash-verifiable primary institutional PDFs from the dated public-submission coverage register.",
            "non_inference": "Absence from this batch is not evidence that an actor did not submit or exert influence; ASFA and AustralianSuper were excluded when automated acquisition was blocked and are tracked in the separate access-completion batch.",
        },
        "review_order": ["entity", "event", "relationship", "claim"],
        "sources": batch_sources,
        "expected_totals": totals,
    }
    BATCH_PATH.write_text(json.dumps(batch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
