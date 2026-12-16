# Institutional profile — proposed bounded prototype scope

**Date:** 3 October 2026  
**Status:** Proposed after steps 1–2; implementation and P acceptance not started  
**Basis:** [Completed cross-domain audit](Cross_domain_link_audit.md)

## Proposed research question

For one canonical organisation in the frozen corpus, which reviewed reform-role records and procurement notices refer to that exact ID, and what separate, explicitly labelled appointment-review context is available?

This is narrower than a three-way appointments/procurement/2026-position profile. The audit found no exact-ID intersections between those three primary application populations. The prototype must make that limitation useful and visible, not conceal it with inferred links.

## Recommended first slice: APRA

Use organisation `ent-2fce6be6cb3557e0b5e94ebe91d9c61c` and the existing 1 October snapshot only.

1. **Identity:** organisation name, canonical ID, existing identifiers and record-specific identity evidence.
2. **Historical reform role:** the two existing `ADMINISTERS` and `IMPLEMENTS` relationships and two explicitly linked APRA events. Label these as 2021 reform context, retain their dates and sources, and do not assert a 2026 stance.
3. **Procurement:** the ten included APRA notices and ten associated relationships. Show contract IDs, supplier endpoints, dates, original notice evidence and reported-value caveats; do not imply these contracts concern the reform.
4. **2026 positions:** “No verified position claim for this canonical ID in the selected 2026 corpus.” Do not substitute a regulator's function for an expressed position.
5. **Separate appointment-review context:** if approved for the prototype, show a visibly non-canonical navigation reference to the distinct APRA Executive Board (`ent-c8c185f2313b5cc5b6af6c3d5c7d3be1`). Cite the approved body review, state that no canonical parent edge exists, and link to its four reviewed appointment rows without attributing those rows or the organisation's contracts to one another.

Each section must expose its inclusion rule, snapshot, record IDs, evidence and missingness. The profile is a read-only composition of existing records, not a new asserted relationship or exportable dossier. It must not calculate cross-domain causal paths, scores or apparent simultaneity.

## Optional acceptance comparator: ACCC

The ACCC organisation has 18 included procurement notices and a contextual review reference to the distinct Commission arrangement, which has 13 reviewed and two held appointment rows. It has no matching 2026 position claims or reform-context records under the audited rules. This makes a useful second case for honest empty states, organisation/body separation and held-row exclusion. It is optional, not necessary to the smallest first slice.

## Explicit exclusions

- No Treasury identity merge, combined Treasury totals or Board of Taxation parent assignment.
- No creation of an RBA organisation or a new body–organisation predicate.
- No alias/name-based joining or inheritance of an organisation's powers, contracts or positions by its board or members.
- No held-record release, expanded population, fresh source acquisition or canonical write.
- No hosted registration, website publication, live database connection, HTTP deployment or MCP activation.
- No global temporal filter unless its distinct semantics for each record type are first specified. Initial rendering should state each record's dates separately.

## Acceptance before handoff

Reconcile every displayed record to the audited IDs and evidence; reproduce APRA's 10 notices, 10 procurement relationships, two historical reform relationships and two context events; show zero APRA 2026 position claims accurately. Test organisation/body separation and absence of contextual-edge promotion. Preserve the six appointment holds, eleven procurement source/review items and all source-status caveats. Verify offline loading, keyboard access, narrow layouts and zero automatic network requests. Conduct an explicitly agent-assisted P review only after implementation, without treating that review as user approval.

**Next decision:** approve this bounded local prototype scope, including whether to include the labelled board-review navigation and optional ACCC comparator. Steps 1–2 are complete; no prototype is being built under their authority.
