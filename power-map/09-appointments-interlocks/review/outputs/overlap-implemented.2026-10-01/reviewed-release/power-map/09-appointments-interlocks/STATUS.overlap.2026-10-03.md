# Appointments checkpoint — approved local overlap view complete

**Date:** 3 October 2026  
**Status:** Local implementation and agent-assisted P acceptance complete; deployment remains paused  
**Predecessor:** [P browser review and proposed specification](STATUS.browser-review.2026-10-01.md)  
**Authority:** [Explicit user approval of D1–D8](../06-phase3/appointments-overlap-approval.2026-10-01.json)

Open the [appointments browser](../apps/appointments-browser/index.html), refresh an already-open copy and select **Shared appointees**. Version 0.2.0 adds a person-by-body matrix, pair-specific timelines, on-date/window and body filters, and evidence linked to both exact backing appointment rows. It uses a strict versioned derived contract and deterministic offline witness builder, with matching Python and JavaScript query behaviour. The original appointment model remains byte-for-byte unchanged.

At the explicitly selected snapshot date, 1 October 2026, there are two distinct people, two distinct body pairs, two person–body-pair results and two supporting row pairs:

| Person | Body pair | Full declared-term intersection, inclusive |
| --- | --- | --- |
| Gina Cass-Gottlieb | ACCC Commission / RBA Payments System Board | 1 August 2023–20 March 2027 |
| John Lonsdale | APRA Executive Board / RBA Payments System Board | 1 November 2022–30 October 2027 |

The query-clipped interval is separate from each full intersection and original term. John Lonsdale's 31 October APRA commencement does not change his 1 November PSB commencement. Andrea Laing's same-body roles do not create an overlap. All six holds, 18 held queue items and two vacancies remain excluded. The result is `computed_declared_term_overlap`, with `canonical_record: false`; it does not establish actual concurrent service, coordination, influence or directorship.

## Verification and review

- 216 Python tests passed with PostgreSQL enabled against the isolated verification database, with zero skips; 13 JavaScript tests passed, including 19 production and six synthetic cross-runtime agreement cases.
- Seven analytical browser scenario groups and seven baseline workflow checks passed offline. The expanded P regression checked all 42 occupied rows, 144 term boundaries, 130 displayed row-evidence cards and 110 canonical note targets.
- Both positive examples, inclusive boundaries, same-body exclusions, same-name/different-ID fixtures, duplicate-role counting, interval gaps, non-simultaneous three-body windows and strict contract rejection were checked.
- Desktop, 375px and 320px layouts and keyboard navigation passed. A pre-release resized screenshot displayed a repeated paint fragment; DOM inspection found one inspector and fresh narrow-screen captures were clean. The final acceptance captures are in `overlap-browser.2026-10-03/`.
- P-01 is closed: ordinary conflicting-date holds no longer receive the 2099-specific warning; sentinel-bearing holds still do.
- All 95 frozen input files, the 26-file prior review packet, seven source archives, 3,193 generated notes plus their manifest and the protected research note were verified unchanged. Seventeen reference-only sources retain that status; no live source availability or new substantive source review is claimed.

[P acceptance report](review/outputs/overlap-implemented.2026-10-01/P_overlap_acceptance_review.md) · [Test record](review/outputs/overlap-implemented.2026-10-01/test-verification.json) · [Release lock](review/outputs/overlap-implemented.2026-10-01/overlap-release-lock.json)

The packet directory retains its 1 October implementation-start date; acceptance was completed on 3 October. The proposed specification, prior P review and original approval are preserved. P denotes the reviewer role exercised by the assistant; this is not an independent human signature or an additional user approval.

## Boundary and next gate

No canonical database was connected for the build or browser, no canonical write or hold release occurred, and no source was acquired. PostgreSQL regression tests used only the separate verification database. No hosted registry, website, HTTP service or MCP was registered or deployed.

The approved local sequence is complete. A new source/population extension, resolution of a hold, canonical change or hosted/live integration requires a separately scoped successor. MCP and HTTP deployment remain paused. This appointments pilot remains one institutional mechanism within the broader domain-neutral Australian power map, not the boundary of the project.
