# 2026 submission relationship review

**Status:** Review-ready; not approved or applied  
**Reviewed:** 16 September 2026  
**Scope:** Nine `SUBMITS_TO` relationship proposals from the 2026 superannuation performance-test submission expansion and access-completion batches

## Recommendation

Approve nine new declared relationships. Each edge runs from the verified submitting organisation to the canonical 2026 performance-test reform process.

| Submission actor | Subject entity | Basis event | Proposed relationship | Recommended action |
|---|---|---|---|---|
| Australian Investment Council | `ent-eb7c045e72215735a1e4e4734ed254be` | `evt-e1974b35c38e58ddb20c47519b77fb42` | `rel-0b8db8a8dd2553ce85d67e78da82a9e9` | Create |
| Association of Superannuation Funds of Australia | `ent-f6ced489a66456c29d578c0264050143` | `evt-d737beba427652549d896da820a456f6` | `rel-01130b7d43735b2e8b50f73d2d43f54c` | Create |
| Australian Sustainable Finance Institute | `ent-adfa8ff7654655668f51c03d24c66100` | `evt-c62e797da7095d4d897d30e445bd28f9` | `rel-698f443631e45ab4b025852b258fdfaa` | Create |
| AustralianSuper | `ent-3987d1702e27584bb62699e870eb1202` | `evt-c152748061205c01a6108798ec8618b7` | `rel-d2b40cd5bcd55dbbb89e37c337cfa14a` | Create |
| Clean Energy Investor Group | `ent-8d7ee6e8cf095546adbf1747dc0cab06` | `evt-8d9a8e817b9b580c8d86d471be14fb2a` | `rel-a2eb76c690ff58b7bf41f056770eebb1` | Create |
| CFA Society Australia | `ent-561f3071c3485b49a2f623ee519cb7f8` | `evt-58cd39fbd30256b49af6e2b391ed717e` | `rel-905c316a957f5e82994e21f52272de7d` | Create |
| The Conexus Institute | `ent-2ce5f8b697dc55acb688be5a3fe328a2` | `evt-8236fdab1c0056f590cbfd5065b3eff9` | `rel-c2cb005ce82457d7ad9cba65159d729f` | Create |
| Rest Super | `ent-2e3ae33250035cd29e06ab418b25b589` | `evt-0d47e90f3a745bca8611e532d4737ebe` | `rel-7d3b8e0cb0ee55f1a480d1940ecff726` | Create |
| Responsible Investment Association Australasia | `ent-7d3553f2a9a05615b3f98244c42b123d` | `evt-a5fdf415485a5879b9d03952d7d9f799` | `rel-3654c8b0140f55b0bcf101c6f1c76e5c` | Create |

## Shared relationship semantics

All nine proposals use:

- predicate `SUBMITS_TO`;
- object and reform entity `ent-20a594711c355c6fa0f906f7dc8d25d0`;
- assertion type `declared` and confidence `high`;
- resistance channel `CONSULTATIVE` and decision stage `consultation`;
- qualifier `document: public submission`; and
- one source-specific canonical submission event as the basis event.

This relationship means that the organisation formally submitted material to the identified reform process. It does not by itself imply that Treasury adopted the organisation's position, that the organisation had privileged access, or that the submission caused an outcome.

## Rest endpoint

The Rest edge correctly uses `Retail Employees Superannuation Trust` as the submitting organisation. It does not use the separate `REST Super` product. This preserves the organisation-product distinction established during identity adjudication.

## Live pre-approval checks

- All nine relationship decisions are `create`; every batch reports zero held decisions and zero duplicate relationships.
- Each subject resolves to exactly one verified organisation.
- The common object and reform endpoint is the verified 2026 performance-test reform process.
- Every basis event now exists canonically and identifies the same submitter and reform process.
- All proposed relationship IDs are absent from the canonical relationship table.
- Predicate endpoint types pass the controlled-vocabulary rules.
- Each source record retains its page-level evidence anchor.
- No relationship approval metadata has been added and the canonical relationship count remains unchanged by this review.

## Approval gate

The reviewed disposition is **9 create**. Approval and application remain a separate action requiring a named reviewer, timestamp and authorization note, immediate live revalidation, explicit confirmation, and one immutable receipt per source scope.

After this layer is applied, the remaining open records for these sources are 33 component-level policy claims.
