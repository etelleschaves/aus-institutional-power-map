# Appointments — approved manifest and separate application confirmation

Date: 1 October 2026

## Approval recorded

The conversation user stated: “I have reviewed everything. Approved”. This approves the exact review-ready manifest examined in the completed P review. The reviewer codename remains P; the evidence review was agent-assisted, and actual user approval is recorded separately. No claim of an independent human reviewer’s signature is made.

Reviewed predecessor: `man-7ce393b064855ad498c2c8eee619bbf7`.  
SHA-256: `86679ac59179f0b71b7716e90114b250be4dad9071412785be332ce19cc7527e`.

Approved successor: `man-8df9e805ba6759c88eba0bf05fdf35a4`.  
SHA-256: `c16d4adada417d9008f667c6e3baecbd77f32196a8feec04624cd3ae7c54a281`.  
Approval recorded in successor at: 2026-10-01T20:05:01Z.

[User authorization](../../exact-manifest-approval.2026-10-01.json) · [Approved successor](appointments-application-manifest.approved.json) · [Read-only preflight](appointments-application-preflight.approved.json) · [Verification audit](approval-verification.json)

Only approval metadata and the resulting immutable manifest identity changed. The reviewed draft payloads, write contract and implementation locks are identical to the predecessor. Prior capture, research, staging, application and P-review packages remain unchanged.

## Proposed transaction — still not applied

- Create 33 people and five distinct bodies, 36 appointment events and 36 declared MEMBER_OF relationships.
- Add 72 event participants, 36 relationship-event links, 298 exact evidence links and 41 identity decisions (38 creates and three same-batch matches).
- Resolve exactly 113 staged source records and 113 review items. Preserve all 18 held source/review items covering six appointments, and retain both vacancies in the source ledger.
- Install the locked `0007_canonical_manifest_receipts` migration only if still missing, inside the same atomic application transaction, and insert its durable application receipt.
- Preserve the documented source/date caveats and original evidence. No confidence escalation, new identifiers, parent mergers or influence/coordination edges.

Fresh read-only preflight passes. All 21 tracked live data-table counts and fingerprints are unchanged. All 131 source records remain unmatched and all 131 review items open. The receipt schema remains absent; no live migration, canonical application, projection refresh or deployment has occurred.

## Separate exact confirmation required

To authorize this transaction, reply with the following exact line:

```text
APPLY man-8df9e805ba6759c88eba0bf05fdf35a4 c16d4adada417d9008f667c6e3baecbd77f32196a8feec04624cd3ae7c54a281
```

This is a confirmation request, not a command already executed. Approval alone did not supply this token. Immediately before writing, the application must revalidate the exact approved artifact and live state under transaction locks; drift requires fresh preparation and renewed approval.

MCP, HTTP and site deployment remain paused. Held-item release and changes to locked source/review packages are not authorized. Any later projection refresh remains outside this confirmation unless separately scoped.

