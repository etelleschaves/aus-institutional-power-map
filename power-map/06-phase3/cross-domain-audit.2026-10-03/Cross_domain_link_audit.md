# Cross-domain link audit — existing evidence only

**Date:** 3 October 2026  
**Status:** Complete; local audit only, no identity decisions or prototype  
**Authority:** User approved steps 1–2: reconcile the roadmap and audit existing cross-domain connections  
**Basis:** Frozen 1 October 2026 snapshot, SHA-256 `764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483`

## Finding

There is **no exact canonical-entity overlap across the three primary application populations**, and no existing direct canonical relationship or shared event connecting those populations. A three-way profile populated with appointments, procurement and 2026 submission positions cannot currently be assembled by simply joining these applications.

There is one useful exact-ID bridge in the broader reform context: **APRA has historical 2021 implementation records and ten procurement notices**. That supports a narrower first profile. APRA's Executive Board and the ACCC Commission have contextual parent references in the approved appointment review, but neither reference is a canonical relationship. Three Treasury-labelled IDs remain an unresolved identity gap for aggregation.

These are coverage findings about this frozen corpus, not claims that the institutions lack real-world connections. No fresh source research or live database/site inspection was performed.

## 1. Defined populations and complete primary comparison

| Primary application population | Entity count | Record basis |
| --- | ---: | --- |
| Appointments | 38 | 33 reviewed people plus five distinct body arrangements; 36 appointment rows |
| Procurement | 320 | 103 agencies and 217 suppliers in 1,023 included notices; 1,019 distinct relationships |
| 2026 reform positions | 14 | Claimants of the 51 verified component-level position claims |
| Union | 372 | Exact canonical IDs; no cross-population identity matching |

| Pair | Shared canonical IDs | Direct verified typed relationships | Shared canonical events |
| --- | ---: | ---: | ---: |
| Appointments / procurement | 0 | 0 | 0 |
| Appointments / 2026 positions | 0 | 0 | 0 |
| Procurement / 2026 positions | 0 | 0 | 0 |

The machine-readable [audit](cross-domain-audit.json) enumerates every primary entity and its identity evidence, every population ID set, all pairwise comparison results and source hashes. All 36 appointment rows, 1,023 notices and 51 claims were reconciled to canonical endpoints and record-specific evidence. Same names, aliases, shared source documents and contextual parents never add a member to a population.

## 2. Broader reform context — not position claimants

The context audit is a separately labelled pass over endpoints of verified reform-tagged relationships and participants of verified events explicitly linked to a reform. It is not transitive graph traversal and does not turn an event participant or regulator into a submission claimant.

- **2026 strengthening process:** 17 context entities, 16 explicitly linked events and 15 reform-tagged relationships. Fourteen context entities are the existing position claimants. None shares an exact canonical ID with the appointments or procurement populations.
- **2021 Your Future, Your Super performance-test reform:** 83 context entities, 87 explicitly linked events and three reform-tagged relationships. This includes tested products; it is not a count of 83 institutions or decision-makers. Only APRA also occurs in procurement. No appointment entity or 2026 position claimant shares an exact ID with this context population.

### APRA: one supported, bounded bridge

Organisation: [Australian Prudential Regulation Authority](../../07-obsidian/generated/entities/ent-2fce6be6cb3557e0b5e94ebe91d9c61c.md), `ent-2fce6be6cb3557e0b5e94ebe91d9c61c`.

| Existing canonical record | Meaning retained |
| --- | --- |
| [ADMINISTERS](../../07-obsidian/generated/relationships/rel-0be96e3edebf571ba8ef0b25c68aa414.md) | Annual performance-test administration; declared, valid from 1 July 2021, no recorded end |
| [IMPLEMENTS](../../07-obsidian/generated/relationships/rel-e70548025ef556c981db13f764928a9a.md) | Specified performance-test implementation functions; declared, valid from 6 August 2021, no recorded end |
| [First results event](../../07-obsidian/generated/events/evt-apra-first-performance-test-results-2021-08-31.md) | APRA is explicitly recorded as test administrator and publisher |
| [Consequence-rules commencement](../../07-obsidian/generated/events/evt-performance-test-consequence-rules-commenced-2021-08-06.md) | APRA is explicitly recorded as reopening-determination authority |
| Ten `SON3751667` notices and ten `PROCURES_FROM` relationships | APRA is the exact contracting-entity ID; contract dates and evidence remain separate from the reform records |

The notices are `CN4178763`, `CN4193553`, `CN4197853`, `CN4209107`, `CN4213671`, `CN4220704`, `CN4220711`, `CN4233895`, `CN4233905` and `CN4249628`. The JSON audit preserves their exact event/relationship IDs, endpoints, start/end dates and evidence anchors.

APRA has **zero position claims in the current 2026 claimant population**. Its historical regulatory role must not become a displayed 2026 support/opposition stance. Nor does the combination show that its procurement contracts implemented that reform, concerned a common subject, involved its board members or had causal influence. No cross-record time intersection was calculated.

## 3. Five body arrangements — contextual metadata is not an edge

| Body | Existing review context | Appointment rows reviewed / held | Procurement under the referenced organisation | Canonical body–parent edge |
| --- | --- | ---: | ---: | --- |
| APRA Executive Board | APRA organisation ID explicitly referenced | 4 / 0 | 10 notices | None |
| ACCC Commission | ACCC organisation ID explicitly referenced | 13 / 2 | 18 notices | None |
| Board of Taxation | Parent left unresolved; Treasury identity ambiguity noted | 6 / 2 | Not assigned | None |
| RBA Monetary Policy Board | No canonical RBA parent identified in the frozen review | 6 / 1 | Not assigned | None |
| RBA Payments System Board | No canonical RBA parent identified in the frozen review | 7 / 1 | Not assigned | None |

The two explicit parent references come from the preserved [P body review](../../09-appointments-interlocks/review/outputs/p-review.2026-10-01/p-review.json), not from name matching. Their official evidence and source locators remain attached to the body identity records. The APRA and ACCC organisations are distinct from their internal body arrangements; ABNs, contracts, powers and positions may not be copied between them.

A future profile could offer a separately labelled review-context link, subject to its own approved presentation scope. It must not show a canonical parent edge, attribute the organisation's contracts to board members, or roll the two records into one institution ID. Choosing a canonical body–organisation predicate would require a separate semantics/evidence proposal and review.

## 4. Treasury identity gap — record, do not resolve

| Frozen canonical identity | Structured identifier | Recorded use |
| --- | --- | --- |
| [Australian Treasury](../../07-obsidian/generated/entities/ent-04b6dca104c55fa6bf53b31b82115529.md) | Official website `https://treasury.gov.au` | 2026 reform context; no included procurement notices under this ID |
| [Department of the Treasury](../../07-obsidian/generated/entities/ent-5c1cdff7c8bd5ebfa124c3d5a39914ad.md) | AGOR `O-000927` | Agency on 22 included notices |
| [DEPARTMENT OF THE TREASURY](../../07-obsidian/generated/entities/ent-b426c83962e551b2898f651c75de0eae.md) | ABN `92802414793` | Supplier on 12 included notices; original source name Australian Government Actuary |

The last two records have the same normalised canonical name, and their preserved research notes both mention ABN **92 802 414 793**. However, the agency record carries AGOR—not that ABN—as its structured identifier; the reform record carries a website identifier. The audit finds **no cross-entity collision in the structured identifier table**. That result does not prove identity completeness or override the research-note discrepancy.

This is an identity-review candidate, not a finding that all three records must be merged. A separately authorized review should examine legal identity, agency/office scope, source dates, Australian Government Actuary attribution and migration consequences for existing events and evidence. No merge, new alias, identifier assignment, queue mutation or canonical correction was made here. Until reviewed, do not combine their contract totals or assign the Board of Taxation a Treasury parent.

The broad name-collision scan also lists nine other collision groups, largely generic product labels and organisation/product names. They are diagnostics, not nine confirmed identity errors. No name collision was used to join domains.

## 5. Coverage and authority limits

- Six held appointments remain excluded: 18 open source/review items. The two vacancies are not fabricated people or memberships.
- Eleven procurement source/review items remain open: one held identity plus five event and five relationship proposals. There are **29 existing open review items**, not 29 held appointments.
- The audit's new observations are local research artifacts; they were not inserted into the canonical queue.
- Record verification and source registration are distinct. Proposed source registrations, reference-only sources and missing archive hashes remain visible in the audit catalogue.
- Reported contract values are not payments, expenditure, revenue or influence. An unrecorded relationship is not evidence of its real-world absence.
- Dates retain their original meaning. Contract dates, declared appointment terms, reform validity intervals and publication events cannot be collapsed into a single “current influence” timeline.

## 6. Recommended next scope

Start with **one local APRA profile**: historical reform-role records plus ten procurement notices, a clearly empty 2026 position-claim section, and an optional distinctly labelled navigation reference to the separate Executive Board. An ACCC comparison can test procurement plus contextual appointment navigation without a populated reform section. Treasury aggregation and new RBA/parent records remain deferred.

The [proposed prototype scope](Institutional_profile_prototype_scope.proposed.md) is a recommendation produced by this audit, not authorization to implement step 3. No app, database connection, source acquisition, new canonical record, held-record release, hosted route or MCP/HTTP deployment was introduced.
