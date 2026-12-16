# APRA institutional profile — release checkpoint

**Date:** 3 October 2026  
**Status:** accepted local-only implementation, version 0.1.0  
**Review:** P, performed by the assistant; not an independent human sign-off

The approved next step is implemented: a [standalone offline APRA profile](../../apps/institutional-profile/index.html) brings together exact-ID historical reform records and procurement notices, with visibly separate Executive Board review context. It uses the preserved **1 October 2026 snapshot**, not newly retrieved sources or a live database.

## Authority and boundaries

The user's “let's do the recommended next step” is recorded in the [successor scope authorization](../apra-profile-approval.2026-10-03.json). It binds the preserved [proposed scope](../cross-domain-audit.2026-10-03/Institutional_profile_prototype_scope.proposed.md) and [audit](../cross-domain-audit.2026-10-03/README.md). Those earlier records remain unchanged; their proposed status describes their historical point in the workflow.

The release contains two historical reform relationships, two explicitly linked events, ten APRA procurement notices and ten procurement relationships. It explicitly reports **no verified APRA position claim in the selected 2026 corpus**. Four reviewed appointments belong to the separately identified Executive Board. The navigation between organisation and Board is labelled non-canonical review context, not a new parent relationship.

The optional ACCC comparator was not selected and remains deferred. No identity merge, new parent predicate, held-record release, population expansion, source acquisition, canonical write, hosted route, domain-registry change or deployment was performed. MCP and live HTTP activation remain paused.

## Verification

- [Full regression](test-verification.json): 228 Python tests, PostgreSQL enabled on the isolated `maw_aus_phase1_verify` database, zero skips; 18 JavaScript tests. This includes 12 new Python and five new JavaScript profile tests.
- [Final offline browser acceptance](browser-final/browser-acceptance.json): six scenario groups; all ten notices and four Board rows inspected; 352 evidence-card renderings checked; 46 unique inspected record-note targets verified. The final rendered state additionally checked 28 note-link occurrences. These are distinct measurements, not additive record counts.
- Browser coverage includes exact IDs, dates, values, source registration/snapshot caveats, record-specific evidence, search and empty states, keyboard operation, and 1440px/375px/320px layouts. No automatic HTTP requests or JavaScript errors were observed.
- Final desktop and mobile screenshots were visually inspected. The initial `browser/` run is retained as history; `browser-final/` is the accepted run after a singular/plural evidence-label correction and expanded exact-note-link assertions.
- Deterministic regeneration checks the model, HTML and build report. The [release verification](release-verification.json) records preservation of all 3,285 baseline-protected files, including prior applications, frozen inputs, generated notes and protected research notes.
- [P acceptance](P_acceptance_review.md) records zero blocking findings within this bounded scope. It is implementation acceptance against existing reviewed evidence, not new factual research or independent human recoding.

The read model SHA-256 is `65c46bac03d783408372f93c2fb203e835eeb6926a6462e51610a1ec5ebdce55`; the canonical snapshot SHA-256 is `764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483`.

## Preserved release

[Application documentation](../../apps/institutional-profile/README.md) provides build and focused-test commands. `reviewed-release/` archives the exact accepted working implementation, generated artifacts, tests and updated roadmap/navigation. The [release lock](apra-profile-release-lock.json) hashes this packet, including the test results, screenshots and acceptance report.

From the vault root, verify the packet and its protected baseline without rewriting anything:

```sh
power-map/system/.venv/bin/python power-map/06-phase3/apra-profile-release.2026-10-03/verify_release.py --check
```

The checker separately reports whether current working files still match the archived release. Future authorized changes must preserve this packet and use successor records; do not rerun the write-once `--tests` or `--seal` modes here.

## Next decision

The APRA-only step is complete. A useful next validation, if approved, is the optional ACCC comparator: it would test an institution with procurement and separate Board-review context but empty reform-role and 2026-position sections. That extension needs its own bounded approval and acceptance; it is not underway.

Broader Phase 4 completion remains open. The six appointment holds, 11 procurement source/review items, Treasury identity gap, body–organisation semantics, archival gaps and deployment controls remain separate workstreams. This local page resolves none of them by implication.
