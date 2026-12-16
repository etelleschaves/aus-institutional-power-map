# 2026 submission-position access completion — staging report

**Snapshot date:** 16 September 2026  
**Batch:** `performance-test-submission-position-access-completion-2026-09-16`  
**Status:** Manually acquired, hash-locked, corrected for multi-page evidence and staged for human review; no semantic proposal in this batch is canonical.

## Outcome

The two previously access-blocked institutional submissions were supplied through normal browser downloads and verified against their official document URLs. Together they add 22 PDF pages and 13 proposals: one new entity, two submission events, two `SUBMITS_TO` relationships and eight component-position claims.

| Source | Pages | Claims | SHA-256 |
| --- | ---: | ---: | --- |
| Association of Superannuation Funds of Australia | 14 | 4 | `771c0f5c08d12effb77a1af75d8ed8b1395b0ab080381fbc757e85777ac0a0a1` |
| AustralianSuper | 8 | 4 | `e4904f6bcf6598d101f82e5c0ef562189b60ed4e6db7f9029491b95c23deab26` |

The completion means all nine public submissions previously classified as `located` or `inaccessible` are now acquired, packaged and staged. The broader 18-entry register is still discovery-led and is not a census of submissions received by Treasury.

## Proposed positions

| Actor | Emerging/alternative benchmarks | Risk-adjusted returns | Routine benchmark review | Externally directed products |
| --- | --- | --- | --- | --- |
| Association of Superannuation Funds of Australia | Conditional | Opposes | Supports | Conditional |
| AustralianSuper | Conditional | Opposes | Supports | Supports |

ASFA prefers Option 1.1 subject to optional use, narrow eligibility and safeguards; it rejects the proposed SRP direction, supports recurring benchmark review and conditions extension to externally directed products on resolving specified platform-design issues.

AustralianSuper supports further work rather than unqualified adoption of Option 1.1, explicitly rejects Option 2, supports Option 3 and supports extending the test to externally directed products.

These are staged interpretations of declared positions. They are not findings of influence, coordination, representativeness or policy effect.

## Identity handling

ASFA has one new organisation proposal and a draft identity decision. AustralianSuper already exists canonically as APRA RSE `R1001693`, ABN `65714394898`. Its package therefore proposes no duplicate entity and resolves the submission event and claims through those existing authoritative identifiers. A draft AustralianSuper event decision was generated because its entity dependency is already satisfied.

## Quality assurance

- Both files are valid, unencrypted PDFs with 22 pages in total.
- Every page was rendered and visually reviewed; no blank, missing, clipped or corrupted page was observed.
- Policy-document adapter `0.3.0` validated all required terms on every declared page and retains multiple evidence anchors when a claim's reasons span pages.
- The five affected multi-page claims now retain two or three anchors: two ASFA claims and three AustralianSuper claims.
- The batch validator confirmed exactly 2 sources, 1 entity, 2 events, 2 relationships and 8 claims.
- PostgreSQL accepted the corrected 13 proposals as unresolved review items and created no canonical semantic record.
- The 13 replaced adapter-`0.2.0` queue items and source records are marked `superseded`; their payloads and resolution notes remain available for audit.
- Across the nine-source staged corpus, PostgreSQL now holds 59 open proposals: 8 entities, 9 events, 9 relationships and 33 claims.
- Canonical totals remain 132 entities, 14 events, 96 relationships and 18 claims.

## Artifacts

- Batch manifest: `submission-position-access-completion.v0.1.0.json`
- Reproducible package generator: `build_submission_access_completion_packages.py`
- Source packages: `source-packages/asfa-performance-test-submission-2026.package.json` and `source-packages/australiansuper-performance-test-submission-2026.package.json`
- Draft decisions: `expansion-2026-submissions/asfa-performance-test-submission-2026.entity-decisions.json` and `expansion-2026-submissions/australiansuper-performance-test-submission-2026.event-decisions.json`
- Coverage register: `submission-coverage-register.2026-09-16.json`
- Derived queue: `submission-import-queue.2026-09-16.json`

The completion-batch SHA-256 is `bc53c2fce0388fd8f8d94e0eadb8264ce94f98a537b063d8639ef752ef545f1e`. The current derived-queue SHA-256 is `049f937f90b7d489e01c176f11d48bb72251076026700b417df8029a21eb1c4f`.

## Next gate

Human review now covers eight draft entity decisions across the expansion, followed by the regenerated AustralianSuper event decision. After approved identity and event decisions are applied, generate and review the remaining event, relationship and claim decisions in dependency order. Corpus-level QA and any comparison or clustering should wait until that canonical review path is complete.
