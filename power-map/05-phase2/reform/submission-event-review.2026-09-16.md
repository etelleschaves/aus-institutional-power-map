# 2026 submission event review

**Status:** Review-ready; not approved or applied  
**Reviewed:** 16 September 2026  
**Scope:** Nine `submission_made` event proposals from the 2026 superannuation performance-test submission expansion and access-completion batches

## Recommendation

Approve nine new submission events. No event match, rejection or hold is recommended.

| Submission actor | Event date | Evidence and date basis | Resolved submitter | Recommended action |
|---|---|---|---|---|
| Australian Investment Council | 19 June 2026, day precision | PDF p. 2 identifies the consultation response; the document displays 19 June 2026 | `ent-eb7c045e72215735a1e4e4734ed254be` | Create `evt-e1974b35c38e58ddb20c47519b77fb42` |
| Association of Superannuation Funds of Australia | 19 June 2026, day precision | PDF p. 2 identifies the submission and displays 19 June 2026 | `ent-f6ced489a66456c29d578c0264050143` | Create `evt-d737beba427652549d896da820a456f6` |
| Australian Sustainable Finance Institute | 19 June 2026, day precision | PDF p. 1 identifies the submission and states June 2026; the package's official publication metadata supplies 19 June 2026 | `ent-adfa8ff7654655668f51c03d24c66100` | Create `evt-c62e797da7095d4d897d30e445bd28f9` |
| AustralianSuper | 19 June 2026, day precision | PDF p. 1 identifies the submission and contains the date 19/06/2026 | `ent-3987d1702e27584bb62699e870eb1202` | Create `evt-c152748061205c01a6108798ec8618b7` |
| Clean Energy Investor Group | 19 June 2026, day precision | PDF p. 1 identifies the consultation response and displays 19 June 2026 | `ent-8d7ee6e8cf095546adbf1747dc0cab06` | Create `evt-8d9a8e817b9b580c8d86d471be14fb2a` |
| CFA Society Australia | Unknown | PDF p. 1 identifies the consultation response but does not establish an event date | `ent-561f3071c3485b49a2f623ee519cb7f8` | Create `evt-58cd39fbd30256b49af6e2b391ed717e` with unknown date precision |
| The Conexus Institute | 26 June 2026, day precision | PDF p. 1 identifies the submission and displays 26 June 2026 | `ent-2ce5f8b697dc55acb688be5a3fe328a2` | Create `evt-8236fdab1c0056f590cbfd5065b3eff9` |
| Rest Super | Unknown | PDF p. 1 identifies the submission and states June 2026 without a day; the submitter now resolves to the existing APRA RSE | `ent-2e3ae33250035cd29e06ab418b25b589` | Create `evt-0d47e90f3a745bca8611e532d4737ebe` with unknown date precision |
| Responsible Investment Association Australasia | 19 June 2026, day precision | PDF p. 1 identifies the submission and displays 19 June 2026 | `ent-7d3553f2a9a05615b3f98244c42b123d` | Create `evt-a5fdf415485a5879b9d03952d7d9f799` |

## Shared event semantics

Each event is typed `submission_made`, has decision stage `consultation`, outcome status `completed`, Commonwealth jurisdiction, and one participant with role `submitter`. Each event links to the same canonical reform node, `ent-20a594711c355c6fa0f906f7dc8d25d0`, through Treasury consultation identifier `c2026-763205`.

The event date records the supported submission or publication date. CFA Society Australia and Rest remain undated rather than inheriting the consultation closing date. This preserves the difference between a known event and an inferred day.

## Live pre-approval checks

- All nine event decisions are `create`; all nine batches report zero held decisions and zero duplicate events.
- Every proposed event ID is absent from the canonical event table.
- Every submitter resolves to exactly one verified canonical organisation.
- Every proposal resolves to the same verified 2026 performance-test reform node.
- Rest resolves to `Retail Employees Superannuation Trust`, not to the separate `REST Super` product.
- The nine source records and their review items remain open and unapplied.
- No event approval metadata has been added and the canonical event count remains unchanged by this review.

## Approval gate

The reviewed disposition is **9 create**. Approval and application remain a separate action requiring a named reviewer, timestamp and authorization note, immediate live revalidation, explicit confirmation, and one immutable receipt per source scope.

After the event layer is applied, the next dependency-ordered stages are the nine `SUBMITS_TO` relationship proposals and then the component-level claim proposals.
