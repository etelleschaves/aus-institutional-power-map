# ACCC profile and two-pilot assessment — release checkpoint

**Date:** 3 October 2026  
**Status:** all three approved steps complete; local-only release 0.1.0  
**Evidence basis:** frozen 1 October 2026 snapshot

## Delivered

1. [Local ACCC institutional profile](../../apps/accc-institutional-profile/index.html): 18 procurement notices and 18 relationships; 13 reviewed appointments to the separately identified Commission arrangement; two held rows explicitly excluded; honest empty reform-context and selected-2026-position sections.
2. [P's row-by-row acceptance](P_acceptance_review.md): agent-assisted implementation review covering every displayed notice and reviewed appointment, roles, dates, evidence and exclusions. P is the reviewer codename; the actual actor is the assistant, not an independent human reviewer.
3. [APRA/ACCC reusable-template assessment](Reusable_template_assessment.md): shared presentation, evidence and coverage components are suitable for reuse, while institution-specific inclusion rules, roles and body-context semantics must stay explicit. A generic engine is not yet implemented.

The [successor authorization](../accc-profile-approval.2026-10-03.json) records the user's approval of this exact sequence and pins the preserved audit/scope and APRA release lock. The prior APRA approval's ACCC-deferred status remains unchanged as a historical record; this successor is the authority for the ACCC addition.

## Scope and interpretation

The ACCC organisation (`ent-6c4ca66180de59919755e0b34b3c695b`) is distinct from the Commission arrangement (`ent-a18cc45239c55f06863bd18f441af86c`). Their contextual review reference is not a canonical parent edge. The 13 reviewed rows include six Associate members, not thirteen full commissioners. Members do not inherit the organisation's contracts, functions or positions.

The page is a bounded exact-ID composition of existing evidence, not a live register, complete institutional profile, power ranking or causal analysis. Contract dates are not the report's publish-date selection window; reported values are not expenditure. Declared appointment terms do not guarantee actual tenure. Empty reform/position sections describe the selected corpus only.

The APRA app and existing appointments browser remain unchanged. Six global appointment holds (18 review items), two vacancies and 11 procurement source/review items remain excluded/unresolved. All 29 open review items remain open.

## Verification

- [Full regression](test-verification.json): **244 Python tests**, PostgreSQL enabled on isolated `maw_aus_phase1_verify`, zero skips; **24 JavaScript tests**. New ACCC coverage contributes 16 Python and six JavaScript tests.
- [Offline browser acceptance and row ledger](browser/browser-acceptance.json): six scenario groups; all 18 notices and 13 reviewed appointment rows; **385 evidence-card renderings**; **92 unique inspected record-note targets**. The final page state separately checked 58 note-link occurrences; these measures are not additive.
- Exact IDs, source cells, reviewed role qualifiers, dates, values, source statuses and excluded held-row IDs were reconciled. Search, no-match and clear states, keyboard focus and 1440px/375px/320px layouts passed. Final desktop/mobile captures were visually inspected.
- No automatic HTTP requests or JavaScript errors occurred in the accepted offline run. An initial test-harness keyboard API typo was corrected before the complete successful rerun; no application change was required.
- Deterministic regeneration validates the strict schema and reproduces JSON, embedded HTML and the build report. [Release verification](release-verification.json) records preservation of all 3,285 baseline-protected files. The builder additionally checks the prior APRA sealed packet and non-navigation working implementation unchanged.
- No canonical database connection, canonical write, source acquisition, identity merge, held-record release or deployment was performed. Regression database access is confined to the isolated test database.

The model SHA-256 is `ca93fb8c22a87af12e157e263dcf71f23453d5db891f6dc9f4a68a0d6cf33714`; the canonical snapshot SHA-256 is `764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483`.

## Preserved release

[Application documentation](../../apps/accc-institutional-profile/README.md) gives reproduction and focused-test commands. `reviewed-release/` archives the exact working implementation, artifacts, test sources and updated current roadmap/navigation. The [release lock](accc-profile-release-lock.json) seals this packet, including the acceptance, assessment, logs and screenshots. Prior APRA/audit packets and their archived roadmap copies are not edited.

From the vault root, check the release without rewriting it:

```sh
power-map/system/.venv/bin/python power-map/06-phase3/accc-profile-release.2026-10-03/verify_release.py --check
```

Do not rerun the write-once `--tests` or `--seal` modes in this packet. Future authorized changes need successor records. The original APRA checker may now report current navigation documents different from its archive; this is the expected, documented roadmap update, not an alteration of APRA's application or sealed release.

## Next decision

If approved, the next engineering step is a shared offline renderer with **only APRA and ACCC adapters**, using these sealed releases as semantic regression fixtures. That would replace duplicated presentation logic in a new successor app while preserving institution-specific rules. It is proposed, not started by this release.

Two Commonwealth-regulator cases do not validate the whole national entity model. Other entity types and jurisdictions remain within the wider project's ambition, with separate evidence/scope reviews. Treasury identity work, canonical body–organisation semantics, source archival gaps and the broader Phase 4 six-question research workflow remain open. MCP activation, HTTP integration and publication remain paused.
