# Validation and review record

5 October 2026 · Government position spine v0.1.0

## Result

Local catalogue validation passes. **27 automated tests pass**, including malformed-input CLI tests. The five protected canonical ontology files still match their before-work SHA-256 hashes. No canonical import, database mutation, external write or MCP deployment was performed.

These are assistant research, implementation and adversarial checks. They are **not human/P approval**, legal certification or confirmation that all Australian positions have been enumerated. Every seed row remains unreviewed.

## Independent review findings resolved

| Finding | Resolution | Verification |
| --- | --- | --- |
| States appeared under an AU node meaning Commonwealth government | Added a separate Australia national scope container, with explicitly non-authority parent links | State/Commonwealth parent semantics and cycle tests |
| No appropriate template for unicameral Assembly members | Added `unicameral_assembly_member` | 211 role templates; source notes preserved |
| CLI tried to summarise malformed data after detecting schema errors | Summary now runs only for valid data; unreadable/invalid JSON returns structured failure | Missing-required-field and malformed-JSON CLI tests |
| Body/title uniqueness would reject separately evidenced jobs with the same title | Same-title collisions now produce identity-review warnings, never automatic merging | Warning test; local IDs and readable keys remain unique |

The state/territory review found no erroneous state seed/body mappings or invented singleton offices among the 23 supplied examples. The Commonwealth review found no material change to the 18 supplied examples' source descriptions or limitations. This is bounded evidence-preservation review, not a fresh legal examination of every source.

## Acceptance safeguards

| Case | Mechanically enforced here | Still requires research or future schema work |
| --- | --- | --- |
| Role type is not an office | Separate tables; position requires context, type and evidence links | A reviewer must check the source actually identifies a particular position rather than only a grade/category |
| Pool is not invented numbered seats | Pool representation and non-empty boundary required; no capacity field values permitted | Semantic detection of fictional numbered seats and decisions about persistent electoral/appointment identities |
| Job, office and formal appointment differ | Position-form distinction and multiple role tags; combined registrar row not split into inferred people | Appointment decomposition and separately evidenced appointment links |
| Branch/function is not one universal hierarchy | Multiple function facets permitted | Legal classification, tribunal character, mixed functions and independence |
| Portfolio is not direction | No authority/control/reporting relationship fields accepted in this seed schema | Reviewed evidence and schema mapping before adding any such relationship |
| Capacity is not occupancy or published count | Capacities must be null in v0.1.0 | Separate dated measures for statutory maximum, authorised establishment, occupied count and published count |
| Omission is not vacancy/abolition | Current/vacancy status fixed to not assessed | Positive evidence and schema extension before making vacancy or lifecycle claims |
| Acting is not a new substantive office | No holder/tenure/acting-appointment records accepted | Time-bounded occupancy and exercise-of-function relationships later |
| Rename is not automatic continuity | Stable local identifiers documented; duplicate IDs/keys rejected; title collisions warned | Historical identity decisions, aliases, succession and change events |
| Retrieval is not legal validity | Separate observation/validity fields; ISO dates, ordered periods and snapshot dates checked | Source publication/effective dates and substantive currency checks |
| Sample is not complete universe | No denominator, percentage or national-completeness claim permitted; every scope/domain cell accounted for | Source-universe definitions and row-disposition reconciliation in a later version |
| Discovered is not inspected | Position evidence must resolve to read HTML; unknown/unread source references rejected | Claim-to-locator adequacy, source authority, archival permissions and row-by-row human review |

The schema is intentionally narrow. An evidence-supported addition outside this seed contract should go through a versioned extension, not weaken a guard to force an import.

## Test scope and limits

Automated tests cover schema validity, source/type/body references, duplicate IDs, source access, pool boundaries, unsupported holders/capacity/vacancy/canonical flags, date errors, coverage drift, jurisdiction semantics, protected-file hashes and robust CLI failures.

They do not validate constitutional law, inspect webpage meaning, guarantee the absence of personal information hidden in arbitrary prose, certify URL permanence, infer source completeness, or establish that a renamed office is legally continuous. No live network or database access is used by the checks.

The writing workflow kept the guide, taxonomy, seed register and source map separate so proposals cannot be mistaken for sourced office records. The next substantive review should work through the seed register row by row and record actual reviewer decisions; none are pre-approved here.
