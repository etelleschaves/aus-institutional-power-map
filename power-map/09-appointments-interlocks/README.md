# Commonwealth appointments and interlocks

**Status:** Proposed Domain 3; awaiting coworker approval before source capture or pilot ingestion  
**Selection date:** 27 September 2026  
**Proposed pilot:** current appointment rows displayed on five named Treasury-portfolio body pages in Directory/OAR

## Why this is the recommended third domain

This domain tests a mechanism the first two domains do not: dated relationships between people, public offices and government bodies. The official Directory/OAR pages provide names, positions and appointment terms, while the five-page boundary keeps every row reviewable.

The source audit observed 42 occupied appointment rows and two vacancies. Four repeated cross-body name strings make the population useful for testing identity resolution and overlapping appointments. Those repetitions are candidates for review, not automatic person matches.

## Proposed canonical meaning

Each accepted occupied row may create an `appointment` event and a dated `MEMBER_OF` relationship from a reviewed person identity to the relevant body. `HOLDS_OFFICE` is optional and is used only when the source supports a distinct persistent office. `APPOINTS` is optional and is used only when a source directly identifies the actor that exercised appointment authority.

The pilot does not use `SHARES_DIRECTOR_WITH` for generic board or advisory-body overlaps. The application may calculate a non-canonical `shared_appointee` result after both appointments and the person identity are verified. That result means only that the same reviewed person is listed in overlapping appointment periods.

## Human gate

Before any source page is archived or any record is proposed for canonical ingestion, the coworker must approve the exact population, mappings, identity rules, interpretation limits and authority boundary in the locked review packet.

Approval authorises capture and preparation of a 25–50-row review package. It does not authorise canonical application, public deployment, a domain-registry change or MCP deployment.

## Scope artifacts

- `domain-3-source-audit.2026-09-27.md` — official-source feasibility audit and candidate comparison.
- `domain-3-selection-scorecard.2026-09-27.json` — reproducible weighted scorecard.
- `commonwealth-appointments-pilot-scope.v0.1.0.json` — proposed population and semantic contract.
- `review/Commonwealth_appointments_domain_selection_acceptance.2026-09-27.md` — coworker decision sheet.
- `review/commonwealth-appointments-domain-selection-lock.2026-09-27.json` — hash lock for the exact review basis.
- `../01-ontology/schemas/commonwealth_appointments_pilot_scope.schema.v0.1.0.json` — scope schema.

## Current boundary

No source snapshot, canonical record, site route, domain-registry entry or MCP registration has been created for this domain. The next executable step is the coworker decision.
