# Shared institutional profiles — release checkpoint

**Date:** 3 October 2026  
**Status:** approved local shared renderer implemented and accepted, version 0.1.0  
**Evidence basis:** unchanged 1 October 2026 frozen corpus

## Outcome

The [new shared offline application](../../apps/institutional-profiles/index.html) lets a researcher select APRA or ACCC in one interface. Identity, evidence cards, historical records, notice search/inspection, appointment cards, empty sections and provenance now share one renderer. Explicit adapters retain institution-specific inclusion rules, body terminology, role qualifications and exclusions.

The [user's successor authorization](../shared-profile-approval.2026-10-03.json) binds the prior release locks, accepted source models and [reuse assessment](../accc-profile-release.2026-10-03/Reusable_template_assessment.md). The earlier proposals and approvals remain preserved history; this successor authorizes the implementation.

APRA keeps two historical relationships/two events, ten notices/relationships and four separate Board appointments. ACCC keeps eighteen notices/relationships, thirteen reviewed Commission appointments, two held rows excluded, and its empty reform context. Both retain explicit no-verified-claim states in the selected 2026 corpus. No cross-institution aggregation or new canonical connection is introduced.

## Verification

- [Lossless parity report](../../apps/institutional-profiles/semantic-parity.json): every original profile field preserved; zero structural/semantic differences; both original JSON hashes reproduced exactly. The strict envelope registers the source schemas locally and additionally verifies complete payload hashes.
- [Full regression](test-verification.json): **260 Python tests**, PostgreSQL enabled on the isolated verification database with zero skips; **32 JavaScript tests**. This includes 16 new Python and eight new JavaScript shared-renderer tests.
- [Accepted offline browser ledger](browser-accepted/browser-acceptance.json): **15 scenario groups**, every notice and reviewed appointment in both profiles, **737 evidence-card renderings** and **136 unique inspected canonical-note targets**. This validates switching, cleared state, keyboard interaction, unsupported-selector recovery and desktop/mobile layouts as well as row-level content and evidence.
- [P acceptance](P_acceptance_review.md): explicitly agent-assisted, actual actor assistant, no independent human sign-off, zero blocking findings. Final screenshots were visually inspected; two corrected test-harness assumptions are documented.
- Both original apps still reproduce unchanged with their own `--check` commands. Prior sealed packets and non-navigation implementations remain hash-verified. All **3,285 baseline-protected files** remain unchanged.

No source was retrieved, canonical database connected, canonical record written, hold released, identity merged or population expanded. All 29 existing review items remain open. Zero automatic HTTP requests and zero JavaScript errors were observed in the accepted offline run. Hosted registration, publication, HTTP integration and MCP activation remain paused.

## Reproduce and inspect

See [application documentation](../../apps/institutional-profiles/README.md) for build/test commands and entry-URL behaviour. [Adapter metadata](../../apps/institutional-profiles/adapters.json), [shared envelope](../../apps/institutional-profiles/data/profiles.v0.1.0.json), [schema](../contracts/institutional-profiles.v0.1.0.schema.json) and [build report](../../apps/institutional-profiles/build-verification.json) are inspectable locally.

The original [APRA](../../apps/institutional-profile/index.html) and [ACCC](../../apps/accc-institutional-profile/index.html) pages remain available and unchanged. They are reproducible reference fixtures, not overwritten versions of the shared page.

This packet archives the exact working source, artifacts, tests and updated current roadmap/navigation in `reviewed-release/`. Its [release lock](shared-profile-release-lock.json) covers those copies, [release verification](release-verification.json), logs, accepted browser ledger and screenshots. The earlier two browser-attempt screenshot folders are retained as diagnostics, not accepted reports.

From the vault root, verify the sealed release without writing:

```sh
power-map/system/.venv/bin/python power-map/06-phase3/shared-profile-release.2026-10-03/verify_release.py --check
```

Do not rerun the write-once `--tests` or `--seal` modes in this packet. Later authorized work must preserve it and create a successor. Earlier release checkers may report that current roadmap/navigation differs from their archive; those are the explicitly authorized documentation updates, not changes to their apps or sealed packets.

## Remaining boundary

The shared-renderer step is complete. New entity types, institutions and jurisdictions need their own reviewed adapters, evidence and scope; adding a name to the selector is insufficient. Unsupported mechanisms are not assessed, not assumed empty. Treasury identity reconciliation, canonical body–organisation semantics, source archival gaps, held decisions and the broader Phase 4 six-question research workflow remain open.

A useful next validation is to walk a bounded research question through the existing applications against the six original outcome questions, recording supported answers and evidence gaps. That exercise, any new features it motivates, and all live deployment remain separate next decisions, not work started by this release.
