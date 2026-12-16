# Appointments checkpoint — local browser complete

**Date:** 1 October 2026  
**Status:** Local implementation and verification complete; no deployment  
**Predecessor:** [Local projections checkpoint](STATUS.projections.2026-10-01.md)

The user authorized the next addition: a dedicated local appointments browser with person, body, role and date filters, evidence inspection and separate held rows. [Open the application](../apps/appointments-browser/index.html) in a web browser; [usage and implementation notes](../apps/appointments-browser/README.md).

## Delivered

- A self-contained HTML application that works from `file://`, with no server, database connection, CDN or runtime installation.
- A dedicated `appointments-browser` read model and strict `0.1.0` JSON Schema; the three earlier read models and the hosted domain registry are unchanged.
- All 36 reviewed appointment rows, 33 people and five body arrangements from the approved application, plus a separate six-row held ledger and two captured vacancies.
- Inclusive reviewed-term filtering; the default shows all declared terms. Held source dates, including 2099 endpoints, cannot enter date calculations.
- Corrected and original names/dates, row hashes, locators, source registration status, archived/reference-only distinctions, review reasoning, release conditions and local canonical-note links.
- Exact-person navigation between reviewed rows, without computing overlaps or claiming coordination, influence or directorship.

## Verified

The full Python suite passes **200 tests with PostgreSQL enabled and zero skips**, including 11 new browser-model regressions. Seven JavaScript unit tests and seven browser workflow checks pass. Browser checks exercised offline loading, filters, date boundaries, invalid dates, holds, evidence links, keyboard focus and 375/320px layouts, with no JavaScript errors or HTTP requests. Desktop and mobile screenshots were visually inspected.

The deterministic builder checks 95 frozen input files and reconciles all 110 applied targets and 298 canonical evidence links against the applied manifest. All 18 held queue items remain open in the locked audit. The existing 3,193 generated notes, their manifest and protected research note are unchanged.

- [Build verification and hashes](../apps/appointments-browser/build-verification.json)
- [Test verification](../apps/appointments-browser/verification/test-verification.json)
- [Browser workflow verification](../apps/appointments-browser/verification/browser-verification.json)
- [Versioned contract](../06-phase3/contracts/appointments-browser.v0.1.0.schema.json)

## Authority and interpretation remain bounded

The snapshot remains `764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483`. Its approved manifest remains `man-8df9e805ba6759c88eba0bf05fdf35a4`, SHA-256 `c16d4adada417d9008f667c6e3baecbd77f32196a8feec04624cd3ae7c54a281`.

This addition did not connect to or write the canonical database, release holds, change source evidence, approve another manifest, modify the hosted registry or deploy a site, HTTP service or MCP. Regression database writes were confined to disposable test databases/schemas. Agent-assisted P review remains separate from actual user authorization; no independent human signoff is asserted. Register terms do not prove tenure; the five-page population is not a full board census.

## Next recommended step

Conduct a short P-style usability and evidence walkthrough using the four cases in the application README. Any later shared-appointee/overlap view should first specify its research question, date semantics, distinct-body handling and missing-data limits. The six evidence holds require separately reviewed authoritative resolutions. Hosted integration and MCP/HTTP deployment remain separate, unapproved steps.
