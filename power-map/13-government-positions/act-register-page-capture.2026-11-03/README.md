# ACT Register metadata preservation

3 November 2026. **Five metadata pages and the Register copyright page are now preserved locally as six unaltered HTML snapshots.** [Capture receipt](capture-receipt.json) lists raw files, immutable manifests, retrieval times and semantic checks. No upload, publication, catalogue/canonical write or hold release occurred.

## Preserved evidence

| Research reference | Saved content checked |
| --- | --- |
| ACT-S1 — Coroners Act index | R51, R50 and R49 edition labels and date ranges |
| ACT-S5 — Magistrates Court Act index | R105 and its effective date |
| ACT-G2-INDEX — Legislation Act index | R126 and its effective date |
| ACT-S9 — NI2024-323 | Notification, separate commencement provisions and repeal table |
| ACT-S11 — NI2019-766 | Informational-status note, generic notification statement and repeal date/time |
| POLICY-REGISTER | The Register’s explicit referral and link to JACS copyright policy |

The raw HTML contains these substantive statements outside script/style content. It is not merely an application shell. [Semantic checks](semantic-checks.json) give exact phrases and locators; the validator re-extracts them from archived bytes without executing scripts. Embedded images, scripts and other resources were not downloaded, so this is semantic evidence preservation rather than a complete visual/offline-browser mirror.

NI2019-766’s Notes say it is not a notifiable instrument and is included for information. The same page contains a generic notification statement. Both are preserved; archival does not resolve their legal meaning, erase the earlier PDF/register qualification, or establish a new s11(3) exercise. Notification, commencement, effective ranges and repeal remain separate date concepts.

## Policy and provenance

The current saved Register copyright response directly links to the JACS policy. [Decisions](decisions.json) extends the earlier scoped policy assessment to these six exact Register responses under delegated research authority. The recorded JACS CC BY 4.0 terms and exceptions remain the basis, with attribution, unaltered bytes and no endorsement claim. Courts policy was not used. The [local inventory](source-inventory.json) is separate from the frozen global source inventory.

`retrieved_at` records completion of each actual HTTP response during this task. Request-start and response-completion times, requested/effective URLs, HTTP status, content type and digest are in the [retrieval log](retrieval-log.json). Manifest `archived_at` separately records local storage. These captures do not establish when earlier unarchived observations were retrieved or what those earlier pages contained.

**Unresolved capture:** direct retrieval of `https://www.justice.act.gov.au/copyright` returned HTTP 403 after the six successful downloads. No JACS response bytes were saved or archived; no retry or alternate downloader was attempted. This was a source-server refusal, not an automatic-approval rejection. The previously read JACS policy remains reference-only. The Register referral itself is now archived. This limitation does not prevent preserving the independently completed metadata responses under the already documented policy basis.

## Verification and next work

[Verification](verification.json) checks all six raw/manifest pairs, semantic anchors, actual time order, decision attribution and protected state. Run `power-map/system/.venv/bin/python -B power-map/13-government-positions/act-register-page-capture.2026-11-03/validate_packet.py`.

The completed ACT preservation now covers the seven earlier PDFs plus these five metadata pages. The earlier Courts institutional page and JACS policy remain reference-only; complete backup/restore and historical page reconstruction are not claimed. All legal/identity gaps and eleven spine holds remain unchanged. Exercise research was not restarted.

The [next suggested meaningful task](next-step.json) returns to the handover’s contrasting mechanism/jurisdiction programme: a small source-feasibility check for one Queensland health-service delegation. Require an identifiable statutory office, an accessible delegation instrument and a matching public decision before expanding the research; an explicit unavailable-evidence result is acceptable. This is identified, not started. Do not spend further cycles retrying the unchanged JACS denial without a permitted new route or evidence.
