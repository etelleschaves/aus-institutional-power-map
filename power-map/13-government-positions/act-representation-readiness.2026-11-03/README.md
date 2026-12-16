# ACT-G1 representation-readiness review

3 November 2026. **Prepared research; no admission or application.** The subsequent disposition is recorded in the [delegated acceptance ledger](../act-representation-readiness-acceptance.2026-11-03/acceptance-ledger.json) under the [new user delegation](../../00-governance/Delegated_research_auto_approval.2026-11-03.md).

Both accepted concurrent-capacity findings can remain faithfully represented in the existing research ledgers. Neither pair is ready for a canonical capacity link under the frozen model. This is a representation and identity-readiness assessment, not a reversal of ACT1/ACT2 or a claim that offices cannot eventually be admitted.

## Exact proposed decisions

- **ACT-G1-P1:** Retain Chief Magistrate and Chief Coroner as distinct linked research descriptions under the accepted concurrent-capacity finding; leave their canonical entity identities and representation unresolved, without a merge, alias or succession inference.
- **ACT-G1-P2:** Treat the Magistrates Court registrar as a statutory-office candidate and the coronial registrar as its distinct statutory capacity for representation review; reassess the two organisational_job labels separately without recoding either catalogue row.
- **ACT-G1-P3:** Keep the accepted capacity links in the existing research ledgers and mark canonical linkage as not ready under the frozen model; consider a separate representation design only if a machine-queryable capacity rule is required.

## Two comparisons

| Pair | Accepted evidence | Representation finding |
| --- | --- | --- |
| `gpo-0348` Chief Magistrate / `gpo-0382` Chief Coroner | ACT1; Coroners Act s6; underlying Magistrates Court Act s7 | Distinct descriptions and automatic capacity remain supported. Office is conceptually compatible, but canonical identity, office count and rule representation remain undecided. |
| `gpo-0349` Magistrates Court Registrar / `gpo-0383` coronial registrar | ACT2; Magistrates Court Act s9(1); Coroners Act s11(1) | Statutory-office candidate plus distinct coronial capacity is the proposed reading. The old organisational-job labels do not settle statutory classification, employment structure or separate staffing. |

[The matrix](representation-matrix.json) preserves all four original row snapshots, accepted statements and statutory anchors. [Findings](findings.json) separates accepted research, observed contract facts and new analyst recommendations. [Sources](sources.json) pins the local rules and inherited public legal references.

## What the contracts allow

The research identity protocol already supports `concurrent_capacity`. The catalogue's `capacity` field is locked to null, and its position forms are office, organisational job or aggregate. It cannot be repurposed to store a legal capacity relationship.

The canonical vocabulary has nine entity types and 34 predicates. Only APPOINTS, REVIEWS_DECISION_OF and SUCCEEDS permit office-to-office endpoints; none means automatic co-holding. APPOINTS includes exercise, SUCCEEDS means succession, and no decision-review link is established here. HOLDS_OFFICE requires a person and occupancy evidence. Notes or open qualifiers can preserve prose, but do not supply missing governed relationship semantics. A capacity is also not a canonical reform-component Claim.

The existing capacity-hypothesis contract requires unreviewed status and null identity outcome. The accepted ledgers record the later user decisions accurately without rewriting that contract or downgrading acceptance. The joint-arrangement prototype is limited to its approved examples. No extension is necessary merely to preserve the ACT findings.

Null dates are allowed by canonical schemas. Missing full lifecycle dates therefore are not, by themselves, a JSON-schema failure. The remaining need is to choose and evidence the actual time claim; source observation or republication dates cannot silently become establishment, tenure or full authority intervals. Canonical endpoint reconciliation also remains unperformed. The appointments pilot's external-ID exception does not apply to ACT.

## Verification and limits

The validator checks protected files, accepted scopes, source references, release pins and row snapshots. It runs small in-memory contract probes against existing schemas; these are not candidate records or imports. [Verification](verification.json) and [schema probes](schema-probes.json) record the results. Run `power-map/system/.venv/bin/python -B power-map/13-government-positions/act-representation-readiness.2026-11-03/validate_packet.py`.

All eleven spine holds and the separate procurement/appointments queues remain. No catalogue, canonical, schema, vocabulary, holder or validity records changed. No live database, new exercise search or current-law audit was performed. Prior selected visual reviews and temporary-byte hashes are reused; durable archival remains open.

[Gaps](gaps.json) distinguishes identity, registrar classification, representation design and temporal scope. ACT-G1-P1–P3 receive a scoped assistant decision in the separate ledger; the user is not claimed to have individually reviewed them. A separately requested design could then compare research-sidecar and canonical options if machine-queryable capacity rules are needed. This packet does not request or authorize application.
