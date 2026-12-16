# Commonwealth appointments pilot checkpoint

**Date:** 1 October 2026  
**Status:** Captured and prepared for row and body review  
**Current adapter/package revision:** `0.1.1`

The current review document is [Appointments row-by-row review](review/outputs/appointments-pilot.2026-10-01.v0.1.1/Appointments_row_by_row_review.md). The accompanying [JSON package](review/outputs/appointments-pilot.2026-10-01.v0.1.1/appointments-review-package.json) contains every source row, proposal, evidence pointer and unfilled reviewer decision. The [package lock](review/outputs/appointments-pilot.2026-10-01.v0.1.1/appointments-package-lock.json) binds 22 files, including the captured extracts, schemas, implementation, tests and original selection basis.

Package-lock SHA-256: `5fc5864e6b35bbec218213a2c6fa96c71bada8debeef504c600247cb35608077`.

## Results

| Measure | Result |
| --- | ---: |
| Named Directory pages captured | 5 |
| Source rows accounted for | 44 |
| Occupied appointment rows | 42 |
| Vacancy rows | 2 |
| Distinct normalized name strings | 38 |
| Repeated-name candidates across bodies | 3 |
| Repeated-name candidates within one body | 1 |
| Rows reporting 1 January 2099 as an end date | 4 |
| Proposed appointment events | 42 |
| Proposed MEMBER_OF relationships | 42 |
| Provisional body identities | 5 |
| Person proposals before human identity resolution | 42 |
| Verified or applied canonical records | 0 |

The three cross-body candidates are Gina Cass-Gottlieb, Jenny Wilkinson and John Lonsdale. Andrea Laing appears in two roles on the Board of Taxation. All four groups use a shared Directory person link within each group; this is source-internal corroboration for review, not an automatic canonical match. The Jenny Wilkinson interval calculation is held because both source end dates are 2099 values of unresolved meaning.

## Correction to the selection brief

The selection packet's figures of 37 distinct name strings and four cross-body candidates are replaced by the mechanically checked figures of 38 and three. The occupied and vacancy totals match all five earlier page expectations. Because the earlier packet contains no archived individual rows, a complete historical row diff is unavailable; the data does not establish that the population changed between the two dates.

The original 27 September selection files, schema, tests and hashes remain intact as a historical decision basis. Their pending-capture language reflects that earlier checkpoint. This document and the continuation record describe the current state.

## Capture method

The pages were read in the browser on 1 October, from 17:10:51 through 17:11:44 UTC. Direct HTTP downloads returned a protocol error and a timeout. The archived sources are therefore targeted rendered-DOM extracts in JSON. They contain page titles and headings, the last-updated label, all appointment-table cells and row hyperlinks. Cell-boundary whitespace is trimmed; internal spacing is retained. HTTP response headers and original HTML bytes are not available.

The transfer of the complete captured observation array was checked before archival: canonical JSON length `16186` characters and FNV-1a transfer checksum `5429dbc6`. This checksum checks transfer consistency only. Each archived page and row has a separate SHA-256 evidence hash. The observation input file SHA-256 is `a9626e6bd08374122741a5bfaed36ba945ce2c6d3c91ff6ee903bdb8dd5e9d92`.

The archive is attached to the existing catalogue entry `src-australian-government-directory`, whose policy permits references and targeted snapshots. No contact, residential, gender or remuneration fields were promoted into the package.

## Meaning of the proposals

The pilot produces register-declared membership candidates. Each appointment row has its own proposed person ID pending review, so equal names are never silently merged. The five board/body entities provisionally use `arrangement`, with the final type and match decision left for review. APRA and ACCC board identities need particular care to distinguish governing bodies from their parent agencies. The two RBA boards must remain distinguishable.

Every entity, event and relationship is `proposed`. The four 2099 dates remain as reported and carry explicit review flags. No HOLDS_OFFICE, APPOINTS or SHARES_DIRECTOR_WITH record was generated because the table alone does not establish their additional requirements. The review ledger preserves vacancies without creating people or appointment events for them.

## Authority and subsequent work

The user's instruction “continue” on 1 October authorises the reversible source capture and review preparation described in the preceding turn. [The continuation record](review/continuation-authority.2026-10-01.json) records that instruction without attributing a coworker signature or claiming that individual identities have been approved.

The next work is to research and adjudicate the 42 appointment rows and five body identities, resolve the four repeated-name groups and four date flags, and preserve any unresolved rows on hold. Human decisions should be saved as a successor package, leaving the original review basis unchanged. After those decisions, build the canonical-ID-bound manifest and validate it before application. MCP deployment remains paused.

Revision `0.1.1` supersedes the unpublished local preparation under `review/outputs/appointments-pilot.2026-10-01/` and `source/archive/`. Those files retain their original bytes, but used a provisional catalogue-family name. The authoritative package and archive are the versioned `0.1.1` paths above and `source/archive.v0.1.1/`.

## Reproduction

From `power-map/system`, rebuild or verify the exact package using:

```sh
.venv/bin/python -m power_map.appointments_pilot \
  --observations ../09-appointments-interlocks/source/directory-rendered-observations.2026-10-01.json \
  --scope ../09-appointments-interlocks/commonwealth-appointments-pilot-scope.v0.1.0.json \
  --selection-lock ../09-appointments-interlocks/review/commonwealth-appointments-domain-selection-lock.2026-09-27.json \
  --authority ../09-appointments-interlocks/review/continuation-authority.2026-10-01.json \
  --archive ../09-appointments-interlocks/source/archive.v0.1.1 \
  --output ../09-appointments-interlocks/review/outputs/appointments-pilot.2026-10-01.v0.1.1 \
  --workspace-root ../.. \
  --generated-at 2026-10-01T17:32:34Z
```

The command checks the original selection hashes, parses only the five named pages, reuses content-addressed captures, validates all 131 proposed canonical-shaped records, and reparses the archived evidence to reproduce the complete package. It refuses to overwrite different artifact bytes and does not connect to a database.
