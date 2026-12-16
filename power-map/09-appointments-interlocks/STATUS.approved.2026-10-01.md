# Commonwealth appointments — exact manifest approved

Date: 1 October 2026  
Status: User approval recorded; immutable approved successor prepared. Awaiting separate exact-hash APPLY confirmation. No live application or migration.

The user stated “I have reviewed everything. Approved” after the completed agent-assisted P review. This authorization is recorded separately from the assistant's evidence review and from the earlier endpoint-policy acceptance. P remains the designated reviewer codename; no independent human signature is asserted.

## Approved artifacts

- [Approval receipt and exact application confirmation](review/outputs/appointments-approval.2026-10-01/Approved_manifest_confirmation.md)
- [Actual user authorization record](review/exact-manifest-approval.2026-10-01.json)
- [Immutable approved successor](review/outputs/appointments-approval.2026-10-01/appointments-application-manifest.approved.json)
- [Fresh read-only approved-manifest preflight](review/outputs/appointments-approval.2026-10-01/appointments-application-preflight.approved.json)
- [Approval verification and before/after live audit](review/outputs/appointments-approval.2026-10-01/approval-verification.json)
- [Approval package lock](review/outputs/appointments-approval.2026-10-01/appointments-approval-lock.json)
- [Completed P review checkpoint](STATUS.P-review.2026-10-01.md)

Approved successor ID: `man-8df9e805ba6759c88eba0bf05fdf35a4`.  
SHA-256: `c16d4adada417d9008f667c6e3baecbd77f32196a8feec04624cd3ae7c54a281`.

The predecessor remains unchanged: `man-7ce393b064855ad498c2c8eee619bbf7`, SHA-256 `86679ac59179f0b71b7716e90114b250be4dad9071412785be332ce19cc7527e`. The approved successor retains exactly the same draft payloads, write contract and implementation locks; only approval metadata and the resulting manifest identity differ.

## Preserved scope and verification

The approved proposal creates 33 people, five bodies, 36 appointment events and 36 declared memberships. It resolves 113 source/review pairs, adds 298 evidence links and 41 identity decisions, and retains all six held appointments (18 held pairs), both vacancies and all review caveats. The bounded receipt migration, if still absent, would occur only inside the separately confirmed application transaction.

Capture, research, staging, application and P-review locks remain valid. The row mapping check was rerun and passes. Fresh read-only preflight reports named approval present and the separate confirmation gate still outstanding. All 21 tracked live table counts and fingerprints are unchanged; all 131 source records remain unmatched and all 131 review items open. The receipt schema is still absent.

No implementation changed, so the earlier P-review result of 184 passing tests remains the relevant regression run; it was not rerun merely to record approval. No canonical writes, live migrations, projection refreshes or deployments were performed.

## Next gate

Present the exact token in the linked confirmation document and wait for the user's separate confirmation. Do not treat this approval record as that token. Application must perform fresh validation under transaction locks, commit the bounded migration/data/receipt atomically, and verify the receipt and held state afterward. Any drift requires renewed preparation and approval.

MCP, HTTP and site deployment remain paused. Held-item release, new inference types and changes to locked artifacts remain outside scope.
