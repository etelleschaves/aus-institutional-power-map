# Domain 3 source audit and recommendation

**Prepared:** 27 September 2026  
**Status:** Proposed; no source capture or canonical write authorised  
**Decision requested:** select the next bounded institutional mechanism for a 25–50-record vertical slice

## Recommendation

Use **current appointments on five named Treasury-portfolio body pages** as Domain 3. The candidate scored 85/100, ahead of federal political finance at 78/100 and the federal third-party lobbyist register at 74/100.

This is an appointments pilot, not a broad search for elite networks. It adds person identity, public office, concurrent roles and appointment terms to an architecture already tested on superannuation and procurement. Any cross-body overlap is derived only after the underlying appointments and the person's identity are reviewed.

## Scoring method

| Criterion | Weight | Appointments | Political finance | Lobbying register |
| --- | ---: | ---: | ---: | ---: |
| Mission fit | 20 | 5 | 4 | 5 |
| Architecture coverage | 20 | 5 | 4 | 4 |
| Source authority | 15 | 5 | 5 | 5 |
| Population boundary and completeness | 15 | 4 | 3 | 2 |
| Machine readability | 10 | 3 | 5 | 2 |
| Identity feasibility | 10 | 2 | 3 | 3 |
| Temporal quality | 5 | 5 | 3 | 4 |
| Safety manageability | 5 | 3 | 3 | 3 |
| **Weighted total / 100** | **100** | **85** | **78** | **74** |

Ratings run from 1 to 5. Each weighted contribution is `weight × rating ÷ 5`. The companion JSON preserves the inputs and totals.

## Candidate 1: Treasury-portfolio current appointments

### Authority and feasibility

Directory.gov.au is operated by the Department of Finance and combines the Organisation and Appointments Register, AGOR, Senate Order 15 appointment information and key contacts. Portfolio updaters are responsible for keeping their information current. Directory describes the public appointment fields as name, position, start date and end date.

The five proposed pages produced the following feasibility observation on 27 September 2026. These are expected counts for the first capture, not yet archived canonical evidence.

| Source page | Occupied rows | Vacancy rows | Page “last updated” label observed |
| --- | ---: | ---: | --- |
| Australian Prudential Regulation Authority (Board) | 4 | 1 | 19 November 2021 |
| Payments System Board of the Reserve Bank of Australia | 8 | 0 | 11 March 2025 |
| Australian Competition and Consumer Commission (Board) | 15 | 1 | 19 November 2021 |
| Board of Taxation | 8 | 0 | 26 June 2024 |
| Monetary Policy Board of the Reserve Bank of Australia | 7 | 0 | 11 March 2025 |
| **Total** | **42** | **2** |  |

The displayed rows contain 37 distinct normalized name strings. Four name strings recur across two different bodies and one name string occurs in two concurrent roles on the same body. These are identity-review candidates only; name equality never authorises a merge.

### Strengths

- The population is source-defined: every rendered row under “Current board appointments” on exactly five named pages.
- Appointment terms test `valid_from`, `valid_to` and concurrent-role logic.
- The population exercises person/body separation and permits careful testing of distinct offices.
- The row count fits the 25–50-record vertical-slice target.
- Each accepted record can retain an exact page and table-row anchor.

### Limitations and controls

- Directory pages do not expose stable public identifiers for people. Every create or match therefore requires human review.
- A page's “last updated” label may be older than dates appearing in its table. Capture must retain both the retrieval timestamp and the displayed label rather than treating the label as a record timestamp.
- A body's descriptive text can imply additional ex-officio members that are not present in the rendered table. The completeness claim is therefore limited to the rendered rows, not the statutory or actual membership of the body.
- The value `1 January 2099` appears in several end-date cells. It must be retained verbatim until source documentation establishes whether it is an open-ended sentinel.
- Vacancies are part of population reconciliation but are not people and cannot create appointment events.
- Shared appointment records do not prove coordination, control, ideology, access, performance or influence.

## Candidate 2: federal political finance

The AEC Transparency Register has the strongest bulk interface of the three candidates: its download page exports all disclosure-list data as ZIP archives containing individual CSV files. The 2024–25 annual data covers 1 July 2024 to 30 June 2025 and was published on 2 February 2026; the applicable disclosure threshold was $16,900.

The source is authoritative and machine-readable, but the present timing is awkward for a first contract. Transitional rules operate from 1 July 2026 to 30 June 2027, the new scheme begins on 1 January 2027, the threshold changes from $17,300 to $5,000, and annual reporting moves from financial years to calendar years. This remains an excellent later domain once the transition is modeled explicitly.

## Candidate 3: federal third-party lobbyist register

The Attorney-General's Department requires third-party lobbyists and their clients to be registered before lobbying Australian Government representatives. The public fields include organisations, lobbyists, clients and certain former-government positions; changes must be updated within 10 business days, with twice-yearly review.

The boundary is substantively incomplete by design. The Code excludes in-house lobbyists, charities, religious organisations, member-based associations, certain professional contacts, state and territory representatives and opposition representatives. The official source audit found a dynamic public portal but did not identify an advertised bulk-download interface. The register should eventually be modeled as the complete universe of **registrants under the Code**, never as the complete universe of federal influence or government contact.

## Proposed pilot population

Include all rows rendered under “Current board appointments” on the five named Directory pages at the approved capture timestamp. Treat an occupied row as one appointment candidate. Retain a vacancy row only in the source reconciliation ledger.

If the capture differs from the 42 occupied and two vacancy rows observed in this audit, record a row-level delta. Continue only if the same five pages still produce 25–50 occupied rows and the semantic contract remains unchanged; otherwise return to coworker scope review.

## Proposed semantic contract

1. One occupied source row produces one proposed `appointment` event with the source's exact position, start date and end date.
2. A reviewed appointee may have a dated `MEMBER_OF` relationship to the body.
3. A `HOLDS_OFFICE` relationship is optional and requires a distinct persistent office; ordinary member seats are not assigned invented numbered offices.
4. An `APPOINTS` relationship is optional and requires direct evidence of the actor that exercised the appointment authority. Portfolio membership alone is insufficient.
5. `SHARES_DIRECTOR_WITH` is not used for generic shared appointees. A non-canonical application result called `shared_appointee` may be derived only from two verified overlapping appointments and an approved same-person identity.

## Interpretation boundary

The pilot can say that an official register displayed a named person in a stated role for a stated term. It cannot say that the person attended, participated, exercised influence, represented an employer, coordinated with another body, shared an ideology or produced a policy outcome. A missing row is not evidence that a role does not exist outside the rendered source boundary.

## Official sources audited

- Directory.gov.au: About this site; Privacy; Glossary; Reports; the five named body pages.
- Australian Electoral Commission: Published annual returns; Transparency Register downloads; 2024–25 publication notice; transitional rules; scheme comparison.
- Attorney-General's Department: Australian Government Register of Lobbyists; Information for Lobbyists; Lobbying Code of Conduct.

The URLs and the exact five-page boundary are frozen in the proposed scope JSON.
