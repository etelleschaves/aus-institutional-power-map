# Shared local decision case format

5 October 2026

This format gives the planned Decision Case Workbench one way to read different kinds of institutional decisions. It contains two working examples: the 2021 superannuation performance test and the 2024 NDIS non-psychology therapy pricing decision. Both retain six answers, source-labelled actors, institutional mechanisms, dated records, request comparisons and unresolved evidence gaps.

This completes the data-format step, not the application or the underlying research. The records are local research projections. They cannot be imported as canonical claims, activate the MCP, certify human review or close Phase 4. The existing research briefs, source archives and sealed predecessor remain unchanged.

## Start with the examples

- [Performance test case](cases/yfys-2021.case.json): 18 records, five request comparisons, two regulator-reported actions and seven source references.
- [NDIS therapy pricing case](cases/ndis-therapy-2024.case.json): 11 records, one request comparison and 11 source references. No observed implementation record has been invented.
- [Shared schema](schema.json): version 0.1.0, with the same fields and rules for both cases.
- [Original research briefs](../evidence-sprint.2026-10-05/README.md): the human-readable findings and substantive research limits.

The model is not specific to superannuation or disability policy. Actor kinds include organisations, institutional bodies, offices, collectives and institutions. Mechanisms are case-specific descriptions, not a new national ontology. The schema has no fund-specific fields. Two examples demonstrate reuse across these domains; they do not establish suitability for every future case.

## What a case contains

| Part | What it means |
| --- | --- |
| Scope | Jurisdiction, subject, decision window and explicit inclusions and exclusions. |
| Questions | Six scoped answers, simplified status, original status, evidence links and gaps. |
| Actors | Source-labelled participants and roles. A body, office and organisation remain separate. |
| Mechanisms | Named ways an institution could operate, linked to relevant records without asserting causal success. |
| Records | Requests, recommendations, announcements, enacted rules, authority, procedure, stated reasoning, analyst comparisons, reported actions, context and version metadata. |
| Comparisons | Links from a request to any recommendation, documented response and typed outcome. Missing responses have explicit gaps. |
| Sources | Original source-row metadata, locators through evidence anchors, date roles, access limits and reference or archive locations. |
| Gaps | What remains unknown, evidence leads where available, and boundaries on the conclusion. |
| Provenance | Input paths and byte hashes, JSON pointers back to original rows, and existing canonical references kept as references only. |

IDs for actors and records are local to their case. A consumer must pair them with `case_id`; it must not join two organisations merely because their labels or local IDs match. Only the existing APRA actor has a canonical identity reference here. Three earlier canonical entity records are referenced in the performance-test case; their status, confidence and history remain in the pinned predecessor rather than being reissued as new records. There are no NDIS canonical identity assignments.

The two ledgers and briefs remain the authoritative inputs for this conversion. Every original source row is copied without alteration. All NDIS findings, their limits and original question statuses are retained or directly referenced. Performance-test request text and the two observations' numeric and boolean fields are preserved. Access logs and broader research controls remain available in the pinned input ledgers; the output does not duplicate every field of those ledgers or the earlier product-outcome dataset.

## How the comparisons work

In the performance-test example, ASFA's request for a consequence-free trial is a `request`. The selected notice and consecutive-failure provisions are an `enacted_rule`. Their relationship is an `analyst_comparison`. The documented-response field is explicitly `not_established`, linked to a gap. Neither the matching time period nor the comparison becomes evidence that government accepted or rejected ASFA's entire position.

In the NDIS example, AHPA's requested increase, the review's recommendation and the NDIA's announcement are three distinct records. The comparison ends at an `announced_decision`, not a verified original July instrument or observed implementation. The missing Board approval, original instrument and actual implementation remain separate gaps.

An `official_response` record type is available for later evidence, but neither example currently contains one. Implementation records are separate from the comparison's enacted-rule or announcement outcome. A sequence of records does not assert causation, and every comparison explicitly retains `causal_influence_established: false`.

Evidence anchors have their own roles: support, counter, context or metadata. A source can be authoritative about a request without establishing the truth of the request's economic argument. Contrasting requests and final rules are not automatically counter-evidence to the fact that a request was made. No systematic counter-evidence search is claimed in this version.

## Dates and historical knowledge

Each dated record can supply a stage to a future timeline, but its date role must stay visible. Document date, publication date, announced effective date, legal application date, deadline and actual action date are different fields of meaning. Some records have several dates; others have none.

The SCA submission remains May 2021, AHPA's submission March 2024 and the later pricing report 2025. These are not converted into invented first-of-month or first-of-year events. The AHPA article's publication is not a submission receipt date. Conflicting February instrument effect-date labels remain visible in its original metadata.

ASIC's report was published on 24 June 2022. Its notice deadline was 27 September 2021, and exact individual action dates remain unknown. A timeline must not put trustee action on the report publication date. The report is explicitly unavailable at the performance-test case's decision cutoff.

Source availability at the decision cutoff is conservative: only a supported publication date can establish publication by that date. A document date or a later retrieval date cannot do so. The earlier NDIS rules, later report and October version history remain context or metadata. October history does not substitute for the unread original July document. This is not a complete historical knowledge replay.

## Status and display rules

`supported` applies only to the answer's stated scope; it is not a canonical review state, confidence score or claim of complete coverage. `partial` means material parts remain unresolved. `unassessed` is available when there is no evidence for an answer. The original research status is retained alongside the simplified status. Both examples mark the bounded public-participation answer supported and the other five answers partial.

The future reader must display record kinds, limits, gaps and source-inspection caveats with the statements they qualify. It must retain undated records, show partial dates without false precision, and separate retrospective evidence from decision-period evidence. It must not infer government response, individual identity, participant benefit or influence from a timeline or network link. Collective trustee and provider labels are not identified people or complete populations.

Remote PDFs remain reference-only and text-inspected where recorded; failed visual checks are not upgraded. Original reuse restrictions remain in force. Hashing an existing local archive verifies its bytes, not its interpretation, completeness, redistribution rights or current legal validity. A source URL is not fetched by these tools.

## Run the checks

From the MAW-AUS workspace root:

```sh
power-map/system/.venv/bin/python -B power-map/11-institutional-explanations/case-format.2026-10-05/tools/validate_cases.py
power-map/system/.venv/bin/python -B power-map/11-institutional-explanations/case-format.2026-10-05/tools/build_cases.py --check
power-map/system/.venv/bin/python -B -m unittest discover -s power-map/11-institutional-explanations/case-format.2026-10-05/tools -p 'test_*.py' -v
```

The generic validator checks schema, references, date precision, provenance, byte hashes and selected semantic rules. The deterministic build check additionally detects changes to the reviewed examples, including a valid-looking reclassification or edited paraphrase that a schema alone could not judge. Tests exercise preservation and deliberate invalid mutations. These checks establish consistency, not independent confirmation of every research conclusion.

The builder is read-only by default. `--write` explicitly regenerates only the two local case JSON files after both validate; it has no database, network or import path. The input hashes are fixed in the adapters. An upstream change must be reviewed, not silently accepted by recomputing hashes. Python and `jsonschema` are already available in the project's virtual environment; no dependency was installed for this step.

All input and asset paths in a case are relative to the MAW-AUS repository root. Original source metadata paths remain untouched and retain their original ledger-relative meaning. The separate `asset_path` resolves existing legal PDFs from that original location. The reader must not reinterpret a legacy relative path as relative to the new case file.

## Verification results

Both generated cases pass validation and deterministic rebuild checks. All 31 new acceptance and regression tests pass, as do the predecessor's 15 tests. The earlier packet's seal and 11 retained source hashes still validate unchanged. The [review record](review-results.json) records these checks and their limits.

A separate assistant reviewed the conversion's meaning and identified two issues, both corrected and covered by regression tests: statutory trustee duties now have a separate actor from ASIC's review sample, and the NDIS mixed-management caveat has its later-report citation attached directly. No remaining blocker was found within that bounded review. This was not independent human coding or P's sign-off. Markdown links were checked; no rendered document-layout certification is claimed.

## Add another case without promoting it

Start with a bounded research question and a dated input ledger. Define the six answers and make missing evidence explicit before choosing presentation features. Assign case-local actor and mechanism IDs; use a canonical reference only when an existing record and exact provenance justify that reference. Do not create an identity merge as a convenience for the reader.

Add an explicit adapter with pinned inputs, source-to-locator associations, date roles and limits. Test every copied finding and every authored comparison against its inputs. A new domain may require a reviewed schema successor rather than forcing an unfamiliar mechanism into an existing label. The two current adapters are fixtures for this version, not an automatic ingest system.

Adding a case, passing validation and completing source review are different steps. Canonical claims, source acquisition, external enquiries and deployment still require their own reviewed workflow.

## What comes next

The next implementation is the offline Decision Case Workbench: a case selector, six-question overview, typed timeline, request and outcome comparison, evidence and gap inspector, and printable brief. It can now consume the two case files through the same interface. No application UI or MCP deployment is included in this step.

In parallel, the substantive research gaps remain: official response evidence for the historical performance-test requests, final NDIS approval, the original July pricing document, observed NDIS implementation and incomplete source visual checks. The three earlier connective candidates do not need to be applied to read these cases. Independent human coding and the broader Phase 4 exit remain open.
