# APRA + ACCC — reusable institutional-profile assessment

**Date:** 3 October 2026  
**Status:** requested assessment complete; a general profile engine is not implemented  
**Basis:** the two local pilots and the same frozen 1 October 2026 evidence corpus

## Conclusion

Use a shared presentation shell with explicit, reviewed institution/domain adapters. Do not make APRA's historical role, its Board structure or its particular counts universal defaults. The ACCC case demonstrates that empty sections and excluded rows are first-class results, not defects to fill with inferred records.

This validates a narrow reusable pattern across two Commonwealth regulatory organisations. It does **not** establish coverage for companies, unions, advocacy groups, funds, offices, people, places or other jurisdictions. Those remain legitimate future subjects of the wider project and require their own evidence and inclusion rules.

## What the two cases demonstrate

| Dimension | APRA pilot | ACCC pilot | Template consequence |
| --- | --- | --- | --- |
| Organisation identity | Exact organisation ID; official-website identifier | Exact organisation ID; existing AGOR identifier | Render identifiers supplied by evidence; never require or invent a universal ABN |
| Historical reform context | Two relationships and two explicit event participations | No matching records under the audited rules across two selected reforms | A section must carry its query scope and a meaningful empty state |
| Selected 2026 positions | Zero verified claims | Zero verified claims | Corpus absence is not silence, neutrality or lack of a view elsewhere |
| Procurement | Ten notices / ten relationships | Eighteen notices / eighteen relationships | Reuse record/evidence inspection; counts describe the selected report cohort, not total contracting or relative power |
| Separate internal arrangement | APRA Executive Board | ACCC Commission (decision-making body) | Use a typed body label, not a universal “board of directors” |
| Reviewed appointments | Four rows: Chair, Deputy Chair, Member | Thirteen rows: Chair, Deputy Chair, Commissioner, Associate member | Preserve exact reviewed roles; do not assign a common bundle of powers |
| Local held rows | No Board rows held | Two Commission rows excluded | Keep exclusions separate from accepted appointments; do not calculate accepted terms from disputed dates |
| Organisation–body connection | Review metadata only | Review metadata only | Non-canonical navigation must remain visually and structurally distinct from a canonical edge |
| Dates | Historical validity, event dates, contracts, declared terms | Contract dates and declared terms; disputed held-row dates excluded | No universal “current” flag or global time overlap without typed semantics |

The ACCC reviewed role mix is one Chair, two Deputy Chairs, four Commissioners and six Associate members. Its two excluded rows are additional source rows, not part of that count. The frozen global queue still contains six held appointments (18 review items), two vacancies and 11 procurement source/review items. Neither profile resolves those gaps.

## What can be reused

1. **Record and evidence display:** stable ID, record kind, exact backing-note link, record review status/confidence, anchor/source IDs, locator, retrieval/publication dates, source registration/capture status and content hash or explicit absence. Verified records must not silently promote their source registration status.
2. **Read-only shell:** identity header, frozen snapshot, section inclusion rules, evidence expansion, keyboard focus, narrow layouts, safe links and local navigation. No automatic source retrieval.
3. **Procurement inspection:** exact contracting-organisation join, CN search, separate event/relationship/supplier evidence, original contract dates and reported-value warning.
4. **Coverage and exclusion display:** present included counts alongside the selected population and excluded/held counts; make the meaning of zero explicit.
5. **Acceptance harness:** deterministic generation, strict schema, exact-ID reconciliation, row-by-row browser assertions, source-status preservation, immutable predecessor checks and separately recorded P/user roles.

The ACCC implementation already reuses APRA's unchanged CSS, pure JavaScript presentation helpers and frozen-input verification chain. Both offline pages embed their runtime assets. Institution-specific model assembly and DOM composition are still separate. That deliberate duplication is a migration candidate, not a claim that a generic engine exists today.

## What must remain explicit in an adapter

- Canonical organisation/body IDs, authorized population and snapshot; never substitute name or alias joins.
- Record inclusion rules and allowed predicates/event participation. APRA's `ADMINISTERS` / `IMPLEMENTS` records do not become defaults for ACCC.
- The distinction between canonical links and contextual body-review references, including the original review citation.
- Role qualifiers and caveats, such as associate membership, Directory-only endpoints, renewals and current-page omissions.
- Per-record time semantics, source selection windows, and held-row release conditions. Displaying a future declared end is not confirmation of future service.
- Evidence and authority for any new institution type, source adapter, parent predicate or identity decision. A reusable renderer grants none of these.

## Proposed successor contract — design direction only

A future versioned profile envelope could carry `subject`, `scope`, `provenance`, `sections` and `exclusions`. Each section would declare its mechanism, inclusion rule, record type, coverage and one explicit state:

- `observed_records`: reviewed records matched the declared scope.
- `no_verified_records_in_scope`: the declared selection was actually evaluated and returned none.
- `not_assessed`: that mechanism was not evaluated or its adapter is unavailable.
- `not_applicable`: only where an explicit reviewed rationale establishes this, never inferred from an empty array.

Keep `canonical_relationships` and `review_context_references` separate. An empty section should include the exact subject ID, selected reforms/source cohort, snapshot and limitations. Unknown or unsupported mechanisms should not be rendered as zero. Do not include a composite power score or implied cross-domain causal path.

## Bounded next implementation, if approved

Extract a shared offline renderer and evidence components, then add **only APRA and ACCC adapters**. Preserve these sealed releases as reference fixtures and publish any combined successor in a new local path. Provide institution selection without aggregating contracts into body/person records. Require per-adapter counts, row IDs, evidence hashes and empty/exclusion semantics to remain equal to the accepted pilots.

Acceptance should include a structural/semantic diff against both frozen models, row-by-row browser checks for both institutions, adverse tests for held-record inclusion, role flattening and contextual-edge promotion, and the full regression suite. The existing APRA and ACCC pages and sealed packets must remain reproducible and unchanged.

This follow-on refactor is **not** performed or authorized by the assessment itself. New institution populations, fresh research, canonical corrections, research-brief export, live HTTP/MCP integration and publication remain separate decisions. The broader Phase 4 six-question research workflow is still open; reusable presentation alone does not satisfy it.

## Evidence trail

- [APRA release and P acceptance](../apra-profile-release.2026-10-03/README.md).
- [ACCC release](README.md), [P row-by-row acceptance](P_acceptance_review.md) and [browser inspection ledger](browser/browser-acceptance.json).
- [Audited scope and mechanism boundaries](../cross-domain-audit.2026-10-03/Institutional_profile_prototype_scope.proposed.md).

No external sources were retrieved for this assessment. It evaluates what the reviewed local records and implementations support, not present-day institutional completeness.
