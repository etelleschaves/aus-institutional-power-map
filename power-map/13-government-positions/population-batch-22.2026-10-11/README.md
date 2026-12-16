# Approved diplomatic and consular office descriptions

11 October 2026

Your **DP1–DP7 approval is applied**. The [combined catalogue](catalog.json) contains **672 descriptions: 615 identifiable descriptions and 57 pools**, across **277 contexts**. This batch adds seven descriptions and four source-scoped contexts while preserving all 665 inherited descriptions unchanged.

The [approval record](approval.json) records your instruction separately from the assistant's recommendations in P's review role. The [application ledger](application-ledger.json) applies each decision once and preserves its evidence, qualifications and dependent context. The [diplomacy review](../diplomacy-review.2026-10-11/README.md) remains frozen, including its historical pending-approval statements.

## Applied descriptions

| Decision | Position ID | Published description | Context and analytical template |
| --- | --- | --- | --- |
| DP1 | gpo-0666 | Ambassador to Japan | Tokyo embassy; `ambassador` |
| DP2 | gpo-0667 | Deputy Ambassador | Tokyo embassy; `diplomatic_mission_deputy` |
| DP3 | gpo-0668 | High Commissioner | Wellington high commission; `high_commissioner` |
| DP4 | gpo-0669 | Deputy High Commissioner | Wellington high commission; `diplomatic_mission_deputy` |
| DP5 | gpo-0670 | Permanent Representative and Ambassador to the United Nations | UN mission in New York; `permanent_representative` |
| DP6 | gpo-0671 | Deputy Permanent Representative and Ambassador to the United Nations | UN mission in New York; `diplomatic_mission_deputy` |
| DP7 | gpo-0672 | Consul-General Los Angeles | Los Angeles consulate-general; `consul_general` |

Contexts are gpb-0274 for Tokyo, gpb-0275 for Wellington, gpb-0276 for the UN mission and gpb-0277 for Los Angeles. They identify the selected institutional settings, not enduring legal entities. Both UN compound titles remain single descriptions. Page-title punctuation, expanded labels and alternative wording on control pages do not create additional positions or approved aliases.

## Qualifications preserved

All seven records use Australian jurisdiction AU and the Commonwealth government level. Overseas host locations do not become Australian jurisdiction nodes. Their `office` form and template mappings are analytical, not findings of statutory establishment, employment or powers. Identity stays provisional; currentness and vacancy stay unassessed. Validity dates, capacity and canonical identity remain null. Detailed duties were not researched, so function facets stay unknown. Broad review status remains unreviewed under the inherited schema; the ledger records the approved, bounded acceptance.

Tokyo's deputy description retains the adjacent January 2026 charge-role appointment and July 2025 deputy-commencement caveat. These anonymous profile events do not establish role-validity dates, present acting status or simultaneous occupancy; no extra charge office is created. Wellington's 5 March 2026 directory update and the separate 20 March 2025 commencement statement likewise keep their distinct meanings. Observation dates, source updates and appointment/posting events are not interchangeable.

The [context projections](source-adapters.json) preserve Australian jurisdiction, host geography, representational destination and formal accreditation as distinct fields. For the UN mission, United States remains an explicitly labelled geographical normalization from New York, NY; the UN is the represented organisation, not the host country. The mission is not the New York consulate. Wellington/Auckland collective representation is not allocated to either individual office. Los Angeles's published service area retains its Southern California and limited-Nevada qualifications, separately from any formal consular district. No credentials, appointment, reporting, employment or accreditation edges are created.

## Sources and coverage

Eleven unique [source adapters](source-adapters.json) project frozen HTML observations: **four primary title sources and seven context or service-scope controls**. Only the four primary sources support position existence-and-label evidence. The other seven support the four contexts. Five corroborating observations remain reference-only in the frozen review and adapter file. Shared primary sources are projected once, not once per position.

The catalogue now contains **682 source observations**: 547 HTML reads, seven PDF reads, 112 unavailable routes and 16 discovery-only observations. These are cumulative observations, not a count of unique publications. This application performs no new retrieval or source reading. Local hashes bind the frozen research records, not unarchived remote HTML bytes. No holder names, contact values or career histories are imported.

Four separate source universes retain their narrow title-field boundaries. All seven selected occurrences are admitted once; they do not establish complete mission staffing, a simultaneous establishment or a national denominator. The other Tokyo leadership profiles, broader countries and four unused diplomatic templates remain research gaps.

Only the **AU/diplomacy** coverage cell changes from not surveyed to sampled, with seven descriptions and their four primary sources. The other 479 cells are unchanged. Coverage is now **101 sampled, 371 not surveyed and eight route-only cells**. Denominators and completion percentages remain null; applicability is not decided. Five existing templates become used, taking mechanical use to **104 of 217**, across **18 families**. The model retains 41 jurisdiction/scope nodes and creates no new templates.

## Verification and preservation

The [manifest](batch-manifest.json) binds the inputs, dependencies and counts. The [verification receipt](verification.json) records the release gate, tests, source-mapping review and preservation checks. The [assembler](assemble_batch.py) reproduces the approved data on standard output without network or database access. The [validator](validate_batch.py) and [tests](test_batch.py) check exact admissions, unique source projection, source-date meanings, geographical qualifications, approval boundaries and inherited data.

The [preservation baseline](preservation-baseline.json) covers **463 earlier package files, 31 receipts and five canonical files**, including the frozen diplomacy review. All 432 artifact references recorded in earlier receipts are checked against their original hashes. Only the mutable government-positions navigation changes outside this new batch.

All **100 tests passed**. The release gate, parent catalogue gate and frozen research gate passed, and independent review found no actionable errors. All 480 coverage memberships were independently recomputed with no mismatches. These checks confirm the bounded application and its preservation guarantees, not current occupancy or national completeness.

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/population-batch-22.2026-10-11/validate_batch.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/population-batch-22.2026-10-11 -p 'test_*.py'
```

## Remaining work

C3, R10–R11 and gpo-0648/0650/0651/0652 remain held. No individual identity case is decided. The frozen [diplomacy gap register](../diplomacy-review.2026-10-11/gaps.json) retains wider mission staffing, charge-role interpretation, formal accreditation, office-specific mechanisms and source/identity work. Consul, honorary consul, diplomatic officer and special envoy still lack standalone examples.

Joint/intergovernmental/inquiry arrangements and military justice remain wholly unpopulated families. A bounded pilot for joint/inquiry arrangements is the recommended next research step, before military justice. Professional workforce coverage, broader jurisdictions and earlier held questions remain separate work.

Canonical ontology v0.3.0 and local schema v0.1.1 remain unchanged. No holder layer, aliases, authority graph, canonical import, database writes, email or other outreach, or MCP deployment is included.
