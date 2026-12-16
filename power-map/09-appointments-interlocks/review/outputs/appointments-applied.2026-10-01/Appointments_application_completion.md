# Appointments application — completion and verification

Date: 1 October 2026

Status: Applied and verified. Committed batch timestamp: 2026-10-01T20:35:03Z.

Approved manifest: `man-8df9e805ba6759c88eba0bf05fdf35a4`.  
SHA-256: `c16d4adada417d9008f667c6e3baecbd77f32196a8feec04624cd3ae7c54a281`.  
Receipt SHA-256: `b5a054ccd595a03d15c2b9fed670f7e0d935e5a582fd14962de63bba733dc365`.

The conversation user supplied the exact APPLY confirmation after approving the reviewed manifest. The frozen application path committed the approved records, review resolutions, receipt migration and durable receipt in one transaction. The exported receipt was then matched to the committed database receipt using a separate read-only connection.

P remains the reviewer codename. The evidence review was agent-assisted for P; actual user approval and exact application confirmation are recorded separately. No independent human signature is asserted.

## Actual changes

| Operation | Committed |
| --- | ---: |
| People / distinct bodies | 33 / 5 |
| Appointment events / declared MEMBER_OF relationships | 36 / 36 |
| Event-participant / relationship-event links | 72 / 36 |
| Exact record-evidence links | 298 |
| Identity decisions | 41: 38 creates and three same-batch matches |
| Source records resolved / review items accepted | 113 / 113 |
| Held source records / held review items | 18 / 18, unchanged and still open |
| Aliases / external identifiers added | 0 / 0 |
| Durable database receipt | 1 for this manifest |

The previously absent `0007_canonical_manifest_receipts` migration was installed in the same transaction. All earlier migration rows and the predicate vocabulary remain unchanged. The application inserted records rather than upserting existing identities.

## Verification

- Exact canonical records and evidence/identity links match the approved manifest's database projection.
- Exported receipt equals the committed receipt; manifest hash, receipt integrity and complete applied/held post-state all verify.
- All 18 held source rows and 18 held queue rows match their pre-application normalized fingerprints. Both vacancies remain in the frozen ledger.
- Source dispositions are 110 created, three matched and 18 unmatched. Review dispositions are 113 accepted and 18 open.
- Every tracked table count changed by exactly the receipt's insert count. Records outside the approved scope match the before-state fingerprints across all 21 tracked data tables.
- All six preceding package locks remain valid: capture, research, staging, application, P review and approval. Original payloads, source/evidence registration and original ingest-run machine counts were not rewritten.
- Implementation was not changed. The prior 184-test regression run remains hash-bound; this turn independently verified the actual live result rather than rerunning the same isolated tests.

Live totals are now 535 entities, 1,162 events, 1,160 relationships, 5,159 record-evidence links and 590 identity resolutions. These totals include all domains, not just this batch.

## Six holds preserved

- Kate Symons — ACCC: conflicting expiry
- Lynne Gallagher — ACCC: conflicting expiry
- Jenny Wilkinson — Tax Board: unresolved 2099 endpoint
- Meredith Leigh — Tax Board: start conflict and unresolved 2099 endpoint
- Jenny Wilkinson — Monetary Policy Board: unresolved 2099 endpoint
- Brad Jones — Payments System Board: unresolved 2099 endpoint

All date and source caveats remain in force. These memberships represent reviewed register declarations, not guaranteed future tenure. Repeated people do not establish influence, coordination or a shared-director relationship. The captured cohort is not asserted to be a complete board census.

## Records

- [Committed application receipt](appointments-application-receipt.json)
- [Pre-application audit](pre-application-audit.json)
- [Post-application verification](post-application-verification.json)
- [Application package lock](appointments-applied-lock.json)
- [Exact user confirmation](../../application-confirmation.2026-10-01.json)
- [Approved manifest](../appointments-approval.2026-10-01/appointments-application-manifest.approved.json)
- [Agent-assisted P review](../p-review.2026-10-01/P_agent_assisted_review.md)

## Remaining boundary and next step

No Obsidian projection, local read model or hosted site was refreshed. MCP, HTTP and site deployment remain paused. No held item was released, no new inference was introduced and no locked artifact was amended.

The recommended next step is a separately scoped refresh of the local Obsidian projection/read models, followed by checking that role qualifiers, original/corrected dates, declaration caveats and hold exclusions remain visible. That refresh has not been performed. Evidence work to resolve the six holds remains a separate successor-review task.

To check this committed manifest again, use `power_map.appointments_apply verify-receipt` with the approved manifest. The old preflight command is intended for unapplied manifests and now correctly rejects already-resolved staging. Do not reinterpret that expected rejection as a failed application or edit the old packets to make them appear current.

