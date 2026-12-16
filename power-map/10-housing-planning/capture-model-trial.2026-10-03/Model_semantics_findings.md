# Waterloo South model semantics findings

**Date:** 3 October 2026  
**Review:** Agent-assisted technical inspection of the frozen ontology and current runtime. No independent human signoff is claimed.  
**Status:** Non-canonical model-trial guidance. No ontology, endpoint-policy, database or deployment change is authorized by this note.

The existing model supports institutional decisions, legal commencement, submissions and some documented responsibilities. It does not yet fully represent delegation chains, provision versions, infrastructure obligations, privacy-preserving resident participation or geographic extents. Passing a JSON schema is not proof that the evidence supports a record or that the record is ready for import.

This review inspected local definitions and implementation, not the underlying Waterloo documents. The examples below describe representation choices, not established case findings. Source-access, rights, identity and evidence holds may leave trial examples reference-only or held. D1–D8 authorize an 8–12-example trial, not new ontology terms, endpoint exceptions, full production extraction or canonical application. [Approved scope basis](power-map/10-housing-planning/scope-review.2026-10-03/Waterloo_scope_decisions.md:10)

## Existing fit and semantic limits

| Material to test | Existing fit | Limit requiring a separate representation or hold |
| --- | --- | --- |
| Conditional council resolution | A `decision` event can preserve what the body resolved and its conditions. | A request for authority is not its grant. Do not invent a delegation relationship or reduce conditional support to unconditional support. |
| Legal commencement | Distinct `publication` and `commencement` events are supported. | Publication, legal effect, agreement execution, fulfilment and retrieval are different dates and occurrences. |
| Institutional submission | `submission_made`, `SUBMITS_TO` and component claims may fit after identity and evidence review. | Participation does not establish influence or acceptance of a request. |
| Reported authority | `RESPONSIBLE_FOR` may fit a documented formal mandate. | An attributed report is not a complete delegation chain. Grantor, instrument, delegate, scope and dates need explicit evidence. |
| Changed provision | Reform components and claims can support analysis. | There is no dedicated provision-version or request–response–disposition model. Use a non-canonical comparison table without asserting causation. |
| Infrastructure obligation | Evidence anchors can record the exact clause and trigger. | An obligation is not a grant, procurement award, payment or completed delivery. No generic obligation predicate exists. |
| Resident or proforma participation | Source-local observations can preserve necessary content without identifying people. | Canonical claims require canonical claimants. Do not fabricate people or collective entities to satisfy that requirement; emails, documents, templates and people are different counting units. |
| Geographic scope | `place` is an existing entity type. | There are no geometry, boundary-version or spatial-relation fields. Proposal area, LEP subareas and agreement land must not be merged by label alone. |

These conclusions follow the [core object definitions](power-map/01-ontology/Canonical_glossary.md:8), [event schema](power-map/01-ontology/schemas/event.schema.v0.1.0.json:30) and [entity schema](power-map/01-ontology/schemas/entity.schema.v0.2.0.json:25). Documents remain evidence records, not ordinary institutional entities. Free-form event attributes or relationship qualifiers can retain detail but cannot change a controlled predicate's meaning.

## Predicate and identity constraints

The vocabulary permits:

- `RESPONSIBLE_FOR`: organisation, office or arrangement → organisation, scheme, product, asset, reform or place.
- `REGULATES`: organisation, office or arrangement → organisation, person, scheme, product or asset; not place or reform.
- `CONSULTS`: organisation, office or arrangement → organisation, person or arrangement; not an undifferentiated place or population.
- `SUBMITS_TO`: organisation or person → organisation, arrangement or reform; not an arrangement as subject.
- `AMENDS`: reform or scheme → reform or scheme; not a document, claim or provision.
- `CAN_VETO_BY`: organisation, office, person or arrangement → reform or scheme. It also requires a named legal, regulatory, fiscal, contractual or operational mechanism.

See the [controlled vocabulary](power-map/01-ontology/controlled-vocabulary.v0.2.0.json:70), [runtime endpoint validation](power-map/system/src/power_map/review.py:466) and [evidence policy](power-map/00-governance/Assertion_and_evidence_policy.md:63). There is no generic delegation, obligation or spatial predicate in this baseline.

Names, role labels, document keys and source URLs do not automatically establish entity identity. Automatic resolution requires trustworthy external identifiers resolving uniquely. General relationship batches require both endpoints to resolve through such identifiers. The appointments exception is explicitly limited to its own approved batch; it cannot authorize Waterloo endpoints. A council organisation, planning role, officeholder and geographic area must remain distinct. [Identity workflow](power-map/00-governance/Identity_and_review_workflow.md:7), [batch rule](power-map/00-governance/Identity_and_review_workflow.md:44), [appointments exception](power-map/09-appointments-interlocks/review/Reviewed_endpoint_contract.DRAFT.2026-10-01.md:8)

## Claims and components need a source context contract

The four approved issue families are research classifications. They are not automatically four canonical components. A component must be a stable, source-defined part of the reform. A provision-specific candidate may fit; an analyst's broad bucket needs further definition and source anchoring. The component schema has a status but no provision-version timeline. [Definitions](power-map/01-ontology/Canonical_glossary.md:56), [component schema](power-map/01-ontology/schemas/reform_component.schema.v0.1.0.json:7)

Claims require a canonical claimant, reform, component and precise anchors. The JSON schema allows a null submission event, but current corpus QA requires every `position` claim to have one. A linked claim must identify its actor as `submitter` or `joint_submitter`, link to the reform, and normally have an event-backed `SUBMITS_TO` relationship. The special joint-submission handling does not establish a general anonymous-participation model. [Claim schema](power-map/01-ontology/schemas/claim.schema.v0.1.0.json:7), [current QA](power-map/system/src/power_map/corpus_qa.py:207)

Consequently, a council decision expressing a position should initially remain an event observation. Do not fabricate a submission event to pass the existing checks. QA also permits at most one claim per claimant/component/submission-event/claim-kind combination; several distinct requests within a broad issue family may need finer components or a separate request table. This is a validation and data-contract gap, not permission to bypass checks. [Semantic duplicate rule](power-map/system/src/power_map/corpus_qa.py:326)

## Time and evidence constraints

Events require at least one canonical participant and one source, and permit nullable dates with explicit precision. Their allowed outcome states do not include `conditional` or `rejected`; preserve those meanings in accurate event descriptions and structured trial observations rather than adding enum values. Runtime checks require canonical participants and reform-typed reform links. [Event schema](power-map/01-ontology/schemas/event.schema.v0.1.0.json:41), [runtime checks](power-map/system/src/power_map/review.py:348)

Retain conflicting source dates separately. Historical effect is not system recording time. Relationships distinguish valid dates from recorded and superseded timestamps; source publication and retrieval dates belong to evidence metadata. Do not backdate a 2026 capture to make it appear contemporaneously known. [Relationship time fields](power-map/01-ontology/schemas/relationship.schema.v0.2.0.json:47)

Page and clause anchors can support scanned documents, but OCR must remain a labelled derivative linked to the original hash and visually checked cited page. The evidence schema has no dedicated OCR-lineage or visual-check object, so keep those receipts in the trial packet. Archived evidence requires a hash and archive location; reference-only evidence must not be labelled archived. Evidence anchor `supports_record_ids` permits entity, event and relationship IDs, not claim IDs; claims use their own anchor links. [Evidence schema](power-map/01-ontology/schemas/evidence.schema.v0.1.0.json:56)

## Recommended trial boundary

For every example, retain its source reference and access treatment, exact locator, proposed identity, assertion type, historical and recording dates, interpretation limit, model-fit finding, holds and actual reviewer role. Use trial-local keys until identity decisions are approved. Label synthetic schema fixtures as fixtures, never as reviewed canonical identities.

Report semantic fit, schema-test outcome, evidence sufficiency and import readiness separately. A held or reference-only example can reveal a modelling requirement without establishing the underlying factual assertion. Before production extraction, present a separate proposed contract for source contexts, institutional identities, privacy-safe participation, provision comparisons, obligations and place extents. Any ontology or migration change remains subject to separate approval.
