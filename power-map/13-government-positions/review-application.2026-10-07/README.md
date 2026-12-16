# Approved parliamentary research review

7 October 2026 · P1 to P9 approved by the user

The user approved all nine recommendations from the assistant's review in P's role. The [approval record](approval.json) preserves the exact instruction and the [adopted recommendations](recommendations.json). It does not attribute the review to a separate human named P.

The approval is applied through a [405-target review ledger](review-ledger.json), four new descriptions in [population batch eighteen](../population-batch-18.2026-10-07/README.md), and a purpose-specific continuity safeguard. It does not approve permanent identity, current officeholders, aliases, canonical merges or a current establishment.

## What each approval does

| Decision | Applied result | Limit retained |
| --- | --- | --- |
| P1 | Accepts the 42 existing shadow descriptions and bounded parliamentary classification | Source-described roles, not verified permanent or statutory offices |
| P2 | Accepts 36 category exclusions and three repetition dispositions | Outside the narrow template does not mean nonexistent; repeated labels do not establish headcount |
| P3 | Admits four exact table descriptions in a new snapshot | All prose variants remain preserved and identity equivalence remains unresolved |
| P4 | Continues four research holds | Approval of the hold does not admit or classify the held label |
| P5 | Accepts 150 historical division contexts | 2025 names and reporting groups, not current boundaries or territorial containment |
| P6 | Accepts 150 derived House descriptions and one non-additive decomposition mapping | Generated wording is not a quoted title; aggregate and components cannot be added together |
| P7 | Accepts nine failed-retrieval clarifications | Attempt dates remain distinct from null substantive-read dates |
| P8 | Accepts six claim-specific temporal records | Source updates, linked-data description, schedule, event-based effect and unknown completion remain distinct |
| P9 | Strengthens the continuity contract for purpose-specific operation | No real continuity case or identity outcome is approved |

The ledger has 401 acceptance or admission entries and four continuing-hold entries. These are heterogeneous review targets, not a count of offices or people. Each entry identifies its frozen target by file, hash and pointer and states the accepted claim. P3 also identifies the newly admitted description. The four holds concern Assistant Treasurer, the two Defence labels, and Choice in Childcare and Early Learning.

## Historical status and scoped acceptance

Old catalogue rows and source records are unchanged, including their historical review statuses. The current catalogue retains the deliberately restrictive v0.1.1 schema. Claim-level acceptance is recorded here rather than replacing a broad status with an ambiguous approved flag.

Consumers should resolve the ledger for the particular claim they intend to use. For example, acceptance of a division's published name does not approve its geographic boundary, and acceptance of a shadow description does not establish a present occupant or a permanent identity. The original House and temporal pilot files remain frozen; this ledger supplies their later scoped review outcome.

## Purpose specific operation

The [versioned continuity schema](continuity-schema.v0.2.0.json) and [validator](validate_continuity.py) distinguish formal determination from operation for a stated purpose. An operative assertion requires an assessment date, an effective rule for that purpose, a completed qualifying trigger and evidence binding that rule to the particular event. A generic event of the right type is not enough to establish that it is the event designated by the rule.

| Proposed assertion | Required evidence |
| --- | --- |
| Formally determined | Completed formal-determination evidence for the matching context |
| Operative for enrolment | Enrolment-specific rule and its evidenced qualifying determination trigger |
| Operative for ordinary-election use | Election-use rule and the specifically designated completed election trigger; determination alone is insufficient |

This reflects the distinction in the [AEC's redistribution guidance](https://www.aec.gov.au/faqs/Redistributions.htm) between enrolment changes and use in House elections. It does not assert that any particular redistribution has reached either stage.

The [actual continuity queue](continuity-proposals.v0.2.0.json) remains empty. Synthetic examples exercise the validator but are not source observations, research cases or approved identities. The release gate preserves the inherited temporal pilot and rejects additions to the sealed empty queue; future factual cases need their own evidence and reviewed release. There is no automatic transition based on the clock and no import or merge operation.

## Verification and remaining work

The [verification receipt](verification.json) records the final checks. All 21 earlier receipts, 329 recorded package files and five canonical files are preserved. The mutable government-positions navigation page is tracked separately. No new external retrieval is claimed by this application; it implements the approved review of existing evidence.

The four held shadow labels remain a research queue. The six executive or parliamentary titles deferred in batch sixteen and the Senate committee secretary category are also still pending. Broader jurisdiction coverage, the five unpopulated role families, House boundary editions and individual continuity cases remain separate work. No holders, outreach, database writes, canonical import or MCP deployment are included.

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/review-application.2026-10-07/validate_reviews.py
power-map/system/.venv/bin/python power-map/13-government-positions/review-application.2026-10-07/validate_continuity.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/review-application.2026-10-07 -p 'test_*.py'
```
