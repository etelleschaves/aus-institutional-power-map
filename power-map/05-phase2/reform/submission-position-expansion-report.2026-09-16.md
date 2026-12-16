# 2026 submission-position expansion — staging report

**Snapshot date:** 16 September 2026  
**Batch:** `performance-test-submission-position-expansion-2026-09-16`  
**Status:** Acquired, hash-locked and staged for human review; no semantic proposal in this batch is canonical.

## Outcome

Seven additional primary institutional submissions were acquired from the dated public-source coverage register. The batch contains 102 PDF pages and 46 proposals: seven entities, seven submission events, seven `SUBMITTED_TO` relationships and 25 component-position claims.

| Source | Pages | Claims | SHA-256 |
| --- | ---: | ---: | --- |
| Australian Investment Council | 11 | 2 | `3db157900c0a0c60aea7cc675750632de14d1a485be61e8557709732aabc0c51` |
| Australian Sustainable Finance Institute | 11 | 4 | `330fb5fac81b8ebfc722784a830b067c8f20cb9255148a38bc798ae6d0aadc6a` |
| Clean Energy Investor Group | 7 | 3 | `62475db620551dccaa5cb0aa3c6ed52e62bbe6ab715ab2543ad01a46bad25f58` |
| CFA Society Australia | 9 | 4 | `fd16b342185dd9e20a29ba4efe1d37ca219fb04933311599171d916db7b76b4f` |
| The Conexus Institute | 33 | 4 | `55d58ca6b6929e872de665218539ab954f49d73f82f27c390d502a6d2c1c4d36` |
| Rest Super | 12 | 4 | `3bc8302a1ff679df045860f885539b5685c5cf295ee8977ba67a57978621b075` |
| Responsible Investment Association Australasia | 19 | 4 | `12e4ab8acfe97927339672a823028aa70f0b0013d91d8584e8acff634951a36b` |

The 25 proposed claims comprise ten `supports`, eleven `conditional` and four `opposes` stances. This is a description of staged declarations, not a finding of influence, coordination, representativeness or final policy effect.

## Proposed position matrix

Blank means that this package proposes no claim for the component. It must not be interpreted as neutrality, opposition or silence across every channel.

| Actor | Emerging/alternative benchmarks | Risk-adjusted returns | Routine benchmark review | Externally directed products |
| --- | --- | --- | --- | --- |
| Australian Investment Council | Conditional | Opposes |  |  |
| Australian Sustainable Finance Institute | Supports | Conditional | Supports | Conditional |
| Clean Energy Investor Group | Supports | Conditional | Conditional |  |
| CFA Society Australia | Supports | Conditional | Supports | Opposes |
| The Conexus Institute | Conditional | Conditional | Supports | Conditional |
| Rest Super | Supports | Opposes | Supports | Supports |
| Responsible Investment Association Australasia | Conditional | Opposes | Supports | Conditional |

Each cell retains the source statement, stated reasons, assertion type, validity date and a page-specific evidence anchor in its package. The matrix is only a compact index to those proposals.

## Initial acquisition exceptions — resolved separately

At the time this seven-source batch was created, two of the nine located submissions could not be acquired reproducibly:

- Association of Superannuation Funds of Australia: the official 14-page PDF was verified in a browser, but the institutional host returned HTTP 403 to the reproducible command-line acquisition path.
- AustralianSuper: the advocacy page exposed the official PDF, but its CDN likewise returned HTTP 403 and did not yield a locally verifiable file.

They were subsequently downloaded by the user through a normal browser, verified and staged in `submission-position-access-completion.v0.1.0.json`. The seven-source batch remains unchanged and continues to exclude them; the current coverage register no longer classifies either source as inaccessible.

## Quality assurance

- All seven files identify as PDFs, have stable SHA-256 hashes and total 102 pages.
- Every page was rendered and reviewed through contact sheets; no missing-page, blank-page or visual-corruption failure was observed.
- The policy-document adapter validated every page locator and required-term set against the acquired bytes.
- The batch validator confirmed exactly 7 sources, 7 entities, 7 events, 7 relationships and 25 claims.
- PostgreSQL accepted all 46 records as unresolved review proposals. It created 46 open review items and no canonical semantic record.
- Canonical totals remained unchanged at 132 entities, 14 events, 96 relationships and 18 claims.
- Seven draft entity-decision manifests were generated. Each proposes one `create` action, remains `draft`, has no reviewer approval and cannot be applied without explicit confirmation.

The Australian Sustainable Finance Institute PDF emits recoverable malformed-object warnings from the PDF parser. Page extraction, anchor validation and full-page rendering nevertheless completed successfully; the original bytes and hash are preserved for audit.

## Artifacts

- Batch manifest: `submission-position-expansion.v0.1.0.json`
- Reproducible package generator: `build_submission_expansion_packages.py`
- Source packages: `source-packages/{aic,asfi,ceig,cfa-australia,conexus,rest,riaa}-performance-test-submission-2026.package.json`
- Draft identity review: `expansion-2026-submissions/*.entity-decisions.json`
- Coverage register: `submission-coverage-register.2026-09-16.json`
- Derived queue: `submission-import-queue.2026-09-16.json`

The batch-manifest SHA-256 is `8acffba89dedabb75d7b3a33f6b998f4a89b8d80805348f812461428777d7bf9`. The current derived-queue SHA-256 is `049f937f90b7d489e01c176f11d48bb72251076026700b417df8029a21eb1c4f`.

## Next gate

Human review must proceed in dependency order. Inspect and explicitly approve or revise the entity identity decisions before building dependent event, relationship and claim manifests. The separate two-source access-completion report records the resolved exceptions. Coverage and corpus-level conclusions must continue to disclose the wider non-census boundary.
