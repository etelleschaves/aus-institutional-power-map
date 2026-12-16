# Appointments: reviewed endpoint contract — DRAFT

Date: 1 October 2026  
Status: Proposed; not adopted or authorized by the research acceptance.

## Decision requested

Permit this bounded appointments batch to resolve relationship endpoints through explicit, named human identity decisions and immutable canonical IDs, instead of requiring an external identifier for each endpoint.

This is a narrow exception to the relationship-batch paragraph in `00-governance/Identity_and_review_workflow.md`. The current rule remains in force until this exception is expressly approved. The staged manifest is technically validated but not application-ready.

## Why the existing rule is insufficient

The approved research supports the people and governing bodies, but it does not establish permanent external identifiers for them. Directory profile links identify source pages; neither names nor those URLs should be promoted into trusted permanent identifiers merely to satisfy an implementation rule.

The general entity workflow already permits human-reviewed creation without an external-identifier match. This proposal extends that explicit human decision to the relationship endpoints, rather than allowing automatic matching.

## Proposed safeguards

1. Scope is only the 36 non-held appointment rows in research plan `aplan-d754af1a940b52ee9bcb50cf4e7db265`, accepted against research lock `c8980dfc1b951e4cf0745a450ed93c7175b1cfa52b8218d38815bba31d5a92dc`.
2. A named reviewer approves each exact identity mapping in the manifest. Every mapping binds an ingest run, source record, open queue item, candidate fingerprint, source anchors, immutable target ID and rationale. Names and source URLs remain evidence, not automatic resolution keys.
3. The application creates 33 people and five distinct governing/advisory bodies before creating their 36 appointment events and 36 MEMBER_OF relationships. Three additional person source records resolve to the corresponding same-batch creates, using the approved same-person decisions. No parent agency is merged with a governing body.
4. Each endpoint must be either created by a manifest identity action or separately resolved to a verified canonical entity by an approved identity decision. Missing, multiple or incompatible mappings fail the whole transaction. This batch does not authorize new matches to existing entities.
5. The six held appointments remain open, including their person-source proposals; no date normalization or canonical records for held-only people are applied. Jenny Wilkinson's two held rows therefore do not produce a canonical person in this batch, despite the accepted same-person research recommendation.
6. Validate subject/object types, exact dates, role qualifiers, evidence links, event dependencies, complete queue membership and live canonical drift immediately before writing. A change requires a new manifest and renewed approval, not an automatic repair.
7. Human identity decisions, records, evidence links and queue resolutions commit atomically. Failure rolls everything back. Preserve original source values and correction rationale, and produce an immutable receipt. Retrying an applied manifest must not duplicate records or evidence.
8. Named manifest approval is separate from the exact-hash application confirmation. This exception grants no deployment authority and does not alter automatic resolution, other batches or any inference rules.

## Alternatives

- Keep the current external-identifier-only rule: leave these membership relationships staged until suitable identifiers are established; do not fabricate identifiers.
- Approve this bounded reviewed-ID exception: implement and test the transactional application path, obtain named approval of the resulting exact manifest, then request separate application confirmation.

Recommendation: approve the bounded reviewed-ID exception. This preserves human accountability without making identifier availability a prerequisite for studying natural persons. Broader ontology or identity-policy changes remain outside this decision.
