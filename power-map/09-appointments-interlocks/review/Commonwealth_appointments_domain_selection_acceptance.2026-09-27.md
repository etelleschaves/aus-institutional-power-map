# Commonwealth appointments Domain 3 selection acceptance

**Prepared:** 27 September 2026  
**Proposed scope version:** `0.1.0`  
**Scope ID:** `treasury-portfolio-current-appointments-2026-09-27`  
**Coworker decision:** Pending  
**MCP status:** Paused; no process or registration deployed

## Decision requested

Approve the bounded Commonwealth appointments pilot as Domain 3 and authorise the team to archive the five approved source pages and prepare a 25–50 occupied-row review package.

Approval does **not** authorise a canonical database write, domain-registry change, public or private application deployment, or MCP deployment. Those remain separate gates.

## Why this candidate

The weighted source audit ranks current Treasury-portfolio appointments first at 85/100, ahead of federal political finance at 78/100 and the federal third-party lobbyist register at 74/100. The proposed five-page population produced 42 occupied rows and two vacancies during feasibility review, adding person identity, dated appointments and concurrent roles without becoming an unbounded people search.

## Ten decisions for approval

Mark each item `approve` or `request_changes` and add a note where necessary.

| # | Decision | Recommendation and evidence | Coworker decision | Notes |
| ---: | --- | --- | --- | --- |
| 1 | Select Domain 3 | Approve current Treasury-portfolio appointments. It has the highest weighted score and tests person/time structures not exercised by the first two domains. |  |  |
| 2 | Freeze the page boundary | Approve exactly five Directory/OAR pages: APRA Board, Payments System Board, ACCC Board, Board of Taxation and Monetary Policy Board. The audit observed 42 occupied rows and two vacancies. |  |  |
| 3 | Define completeness narrowly | Approve “all rows rendered under Current board appointments on the five pages at capture” as the complete population. Do not claim complete statutory membership, ex-officio coverage, historical coverage or all Treasury appointments. |  |  |
| 4 | Preserve person, office and body separation | Approve separate canonical identities. Ordinary member seats must not become invented numbered offices; distinct offices are optional and evidence-dependent. |  |  |
| 5 | Approve event and relationship mapping | Approve one proposed `appointment` event per occupied row and a dated `MEMBER_OF` relationship after identity review. Permit `HOLDS_OFFICE` and `APPOINTS` only under their stated direct-evidence conditions. |  |  |
| 6 | Reject semantic overreach | Approve the rule that generic overlaps do not create `SHARES_DIRECTOR_WITH`. A non-canonical `shared_appointee` view may be computed only from two verified overlapping appointments and an approved same-person identity. |  |  |
| 7 | Approve living-person identity controls | Approve human review for every person create/match and cross-body identity. Equal normalized names are candidates only; source strings and exact evidence anchors must be retained. |  |  |
| 8 | Approve date and source controls | Approve exact source-string retention, separate retrieval and page-update timestamps, and no silent conversion of `1 January 2099` into an open-ended interval. |  |  |
| 9 | Approve interpretation limits | Approve the rule that appointments and shared appointees do not prove participation, influence, access, ideology, coordination, control, performance, representation or policy effect. |  |  |
| 10 | Authorise only the next bounded step | Approve source capture plus preparation of a review package. Keep canonical application, registry changes, site deployment and MCP deployment outside this approval. |  |  |

## Expected pilot reconciliation

| Measure | Audit expectation |
| --- | ---: |
| Approved source pages | 5 |
| Occupied appointment rows | 42 |
| Vacancy rows retained only for reconciliation | 2 |
| Distinct normalized name strings | 37 |
| Cross-body repeated-name candidates requiring human review | 4 |

If the capture changes these counts, the team must produce a row-level delta. If the five pages no longer contain 25–50 occupied rows or their table semantics change, work returns to scope review.

## Reviewer sign-off

| Field | Entry |
| --- | --- |
| Reviewer |  |
| Reviewed at |  |
| Overall decision (`approve` or `request_changes`) |  |
| Notes |  |

Approval must refer to scope ID `treasury-portfolio-current-appointments-2026-09-27` and the SHA-256 of the companion `commonwealth-appointments-domain-selection-lock.2026-09-27.json` supplied with this packet.
