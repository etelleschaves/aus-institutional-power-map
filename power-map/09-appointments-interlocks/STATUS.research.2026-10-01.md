# Commonwealth appointments — research checkpoint

Date: 1 October 2026  
Status: Row-by-row research and local planning complete; human approval and ingestion pending.

## Deliverables

- [Researched decisions: all 42 rows and evidence links](review/outputs/appointments-research.2026-10-01/Appointments_researched_decisions.md)
- [Structured recommendations](review/appointments-research.2026-10-01.json)
- [Deterministic pre-ingest plan](review/outputs/appointments-research.2026-10-01/appointments-research-plan.json)
- [Research lock](review/outputs/appointments-research.2026-10-01/appointments-research-lock.json)
- [Technical verification](review/outputs/appointments-research.2026-10-01/technical-verification.json)
- [Earlier frozen capture checkpoint](STATUS.2026-10-01.md)

Research lock SHA-256: `c8980dfc1b951e4cf0745a450ed93c7175b1cfa52b8218d38815bba31d5a92dc`. It binds nine files. Verification also checks the earlier 22-file capture lock and reproduces the new plan and report. Original capture strings, records and selection evidence remain unchanged.

## Results

| Item | Result |
| --- | ---: |
| Occupied rows researched | 42 |
| Vacancies preserved without people or events | 2 |
| Body modelling recommendations | 5 |
| Explicit same-person recommendations | 4 |
| Recommended people after consolidation | 38 |
| Recommended people plus body identities | 43 |
| Retain reported appointment interval | 35 |
| Recommend corrected interval | 1 |
| Hold interval | 6 |
| Human approvals / canonical writes | 0 / 0 |

Every person has institutional role corroboration beyond the Directory. Not every exact date has an independent second source: single-source dates and historical-versus-current evidence are identified in the report. Recommendations are not a coworker signoff or verified canonical graph.

## Material findings

- Renée Fry-McKibbin: recommend correcting the Directory spelling and 28 February 2028 expiry to **28 February 2030**, supported by both RBA and Treasury. Preserve original values in provenance.
- Ian Kellock: retain **12 August 2024–11 August 2027**. The annual report and Treasury support the Directory over the biography's May dates.
- Andrea Laing: retain the **21 January 2025** membership renewal, expressly supported by the annual report. Her acting-chair appointment remains a separate role of the same person.
- ACCC `Other` rows: recommend **associate member**, not full commissioner or director. The annual report establishes the distinction. The current structure webpage omits five Directory associates; omission alone does not prove cessation.

### Six held rows

| Person and body | Issue |
| --- | --- |
| Brad Jones — Payments System Board | End `2099-01-01` has unresolved meaning. |
| Jenny Wilkinson — Board of Taxation | End `2099-01-01` has unresolved meaning. |
| Jenny Wilkinson — Monetary Policy Board | End `2099-01-01` has unresolved meaning. |
| Meredith Leigh — Board of Taxation | End `2099-01-01` unresolved; biography and report also support a corrected start of 11 October 2021. |
| Kate Symons — ACCC Commission | Directory expiry 25 September 2029 versus annual report 26 September 2029. |
| Lynne Gallagher — ACCC Commission | Directory expiry 4 June 2028 versus annual report 31 May 2028. |

Held rows emit no usable interval. Sentinel dates need stronger term evidence or a separately approved unknown-end representation. The ACCC conflicts need an appointment instrument or authoritative correction. Nothing interprets 2099 as lifetime tenure or silently converts it to an indefinite term.

## Body and coverage boundaries

Recommend distinct `arrangement` identities for APRA Executive Board, ACCC Commission (decision-making body), Board of Taxation and the two RBA boards. This is an explicit modelling choice for human approval, not a claim of identical legal form. Do not merge governing membership with a regulator's legal identity, reuse parent ABNs or transfer powers to people.

Existing APRA and ACCC records provide parent context only; no parent edge is emitted. Three Treasury-labelled organisation records exist, so the Tax Board parent is unresolved. No RBA organisation was found in the baseline; creating one is outside this cohort.

RBA lists nine Monetary Policy Board members; the Directory cohort has seven. The omitted Governor and Deputy Governor are not silently added. No SHARES_DIRECTOR_WITH, APPOINTS, HOLDS_OFFICE, attendance, influence or coordination assertion is generated.

## Verification

The new `power_map.appointments_research` module offers read-only baseline capture, local build and verification only. It validates complete coverage, row hashes, evidence anchors, explicit identity groups, unchanged canonical person population and held-date safeguards. It rejects fabricated approval or deployment authority.

- 25 appointments tests passed, including 11 new tests.
- Full suite: 133 run, 130 passed, three opt-in PostgreSQL integration tests skipped.
- All 21 canonical/ingestion table fingerprints were unchanged in before/after read-only transactions.
- ACCC printed p.158 and Tax Board printed pp.7 and 22 were visually checked. This clarified associate membership and separated initial appointments from renewals.

## Reproduce

From `power-map/system`:

```sh
.venv/bin/python -m power_map.appointments_research build \
  --research ../09-appointments-interlocks/review/appointments-research.2026-10-01.json \
  --baseline ../09-appointments-interlocks/review/canonical-baseline.2026-10-01.json \
  --output ../09-appointments-interlocks/review/outputs/appointments-research.2026-10-01

.venv/bin/python -m power_map.appointments_research verify \
  --output ../09-appointments-interlocks/review/outputs/appointments-research.2026-10-01

.venv/bin/python -m unittest discover -s tests -p 'test_appointments*.py' -v
```

Reproduction cannot apply the plan. A fresh baseline needs a new filename; changed bytes never overwrite an existing artifact.

## Next sequence

1. Approve or amend row dispositions, four identity consolidations and five body modelling choices. The six held rows remain excluded.
2. Implement ingestion and review-queue staging against the approved research. Build the exact manifest from real ingest-run IDs, queue IDs, candidate fingerprints and canonical endpoint resolutions. Directory profile links must not become trustworthy permanent identifiers without an explicit identifier contract.
3. Revalidate live drift and obtain separate application confirmation before the transactional write. Refresh read models and Obsidian projections only after a successful receipt.

This is a **pre-ingest research plan**, not an executable application manifest. No ingest or queue IDs have been fabricated. Site and MCP deployment remain paused.
