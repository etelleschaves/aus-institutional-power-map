# ACT archival-readiness assessment

3 November 2026. **Assessment only: no archival, upload or data application.** The delegated research disposition is in [decisions](decisions.json).

All seven reviewed PDF copies remain present and match their saved hashes. The 13-reference scope also includes six HTML/index references with no local semantic snapshot identified in the research receipts. Repeated references to the same Coroners and Magistrates Court PDFs are counted once. [The matrix](readiness-matrix.json) records each source, edition, locator, hash availability, prior visual scope and missing archival fields.

**None is yet ready for governed archival.** The receipts preserve observation dates, but no precise original retrieval timestamp. They do not supply reviewed ACT source-family mappings, source-specific archive policy decisions, adapter versions or immutable snapshot manifests. The existing 34-source inventory has no ACT Register/Courts mapping. A filename search found no matching content-addressed copy under power-map; it is not proof that no differently named copy exists elsewhere.

The [snapshot convention](../../00-governance/Source_snapshot_convention.md) requires content-addressed bytes, an immutable manifest and a permitted source policy. The capture function implements storage/idempotence; it does not authorize rights or catalogue mappings. File modification times and PDF creation dates must not be substituted for original retrieval time. A later local capture may preserve the existing bytes with honest new capture metadata and explicit unknown original retrieval time; that provenance contract still needs to be specified before use.

## Rights evidence

The [Register homepage](https://www.legislation.act.gov.au/) reserves rights. The [main ACT copyright page](https://www.act.gov.au/copyright) describes a licence for that website with exceptions; applicability to the Register is unestablished. The [alternate ACT page](https://www.act.gov.au/woiajhse23/copyright) also distinguishes linked-site rights. No permission was inferred from public access, search snippets or unrelated document licences.

The [Courts copyright policy](https://www.courts.act.gov.au/corporate/copyright), directly linked from the reviewed Court page, permits specified unaltered personal/internal non-commercial copying. This is conditional evidence for that page, not blanket clearance or an archive. A text keyword scan of the seven PDFs identified no express copying permission; it was not a complete visual rights review. [Sources](sources.json) preserves locators and limits. Policy pages were read through the web tool and remain reference-only.

## Accepted assessment and remaining work

[Findings](findings.json) and [decisions](decisions.json) distinguish prepared recommendations from assistant decisions under delegated authority. ACT-AR1 preserves review-copy/reference status; ACT-AR2 retains the rights distinction; ACT-AR3 requires truthful provenance and a complete governed capture contract. No independent or individual user review is claimed.

ACT-G4 remains open for durable archival; prior selected visual review covers 42 pages across seven PDFs. Existing legal/identity gaps and all eleven spine holds remain unchanged. No source files were copied, relocated, deleted, uploaded or ingested by this assessment; no exercise search was restarted.

The [next bounded task](next-step.json) is an official-policy applicability review and capture-provenance specification for these existing PDFs, stopping before actual archive creation. This can proceed as scoped research under the delegation; unresolved rights are an evidence gap, not an automatic-approval rejection or a request for blanket user permission.

[Verification](verification.json) checks protected state, source copies, reference counts and decision boundaries. Run `power-map/system/.venv/bin/python -B power-map/13-government-positions/act-archive-readiness.2026-11-03/validate_packet.py`. This verifies an assessment, not a completed archive.
