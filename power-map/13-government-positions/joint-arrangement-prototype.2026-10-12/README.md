# Joint arrangement research prototype

12 October 2026

The approved JM1–JM8 design is implemented as a **separate local research file with a typed contract and read-only command-line explorer**. It distinguishes arrangements, participant scopes, home-office eligibility, chair/member roles and selection rules. It uses the two frozen examples—National Cabinet and the Murray–Darling Basin Ministerial Council—without admitting JI1–JI4 to the catalogue.

The [approval record](approval.json) preserves the user's design approval and request for the next step. The [implementation ledger](application-ledger.json) maps each approved choice to its implementation. The [original design review](../joint-arrangement-design.2026-10-12/README.md) remains frozen with its historical pending statements. Design and prototype approval are not approval of actual appointments, office identities or the four held admissions.

## Try the explorer

Run these commands from the MAW-AUS workspace root. They read local files and print results; they do not contact sources or change the research data.

List both arrangements:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/joint-arrangement-prototype.2026-10-12/query.py --list
```

Inspect the Basin chair, including its dependency on the membership appointment rule:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/joint-arrangement-prototype.2026-10-12/query.py --arrangement basin-council --capacity chair
```

Ask whether a water portfolio automatically establishes Basin Council membership:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/joint-arrangement-prototype.2026-10-12/query.py --question Q3
```

Use `--json` for structured output. For example:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/joint-arrangement-prototype.2026-10-12/query.py --question Q4 --json
```

`--arrangement` accepts `ja-arrangement-1`, `ja-arrangement-2`, an exact source label, or the convenient selectors `national-cabinet` and `basin-council`. Those selectors are not approved identity aliases. `--capacity chair` or `--capacity member` filters descriptions, not people or seats. Separate counts are included automatically. Question mode cannot be combined with these filters.

The interface supports six fixed review questions, not arbitrary natural-language research:

| Question | What it checks |
| --- | --- |
| Q1 | Whether National Cabinet chairing implies another Prime Minister office |
| Q2 | Whether the first-minister fragment establishes eight occupied posts |
| Q3 | Whether holding a water portfolio establishes Basin membership |
| Q4 | Whether the Basin chair is an additional independently occupied post |
| Q5 | Whether government ownership of the whole arrangement is established |
| Q6 | What the fixture can certify as current |

Answers join the stored role, eligibility and rule records. They return the source edition, claim locators, review scope, retained holds and unknowns. Q3 returns the dated written-appointment prerequisite without inventing an appointment; Q4 follows the chair rule's dependency without adding another occupied post. An unknown selector, missing option argument, inconsistent fixture or changed protected input causes rejection rather than an unqualified answer.

## What is implemented

The [research fixture](sidecar.json) contains two arrangement descriptions, two participant-scope assertions, four office-eligibility descriptions, four held role descriptions and four selection-rule descriptions. These are separate layers, **not sixteen new offices**. Four original source observations and two title-fragment source universes are preserved. The participant-scope association does not widen either universe into a government-membership census.

The `ja-office` identifiers label unresolved eligibility descriptions, not accepted offices. Candidate and accepted home-office references remain empty. Actual assignments and government-membership edges also remain empty. Role validity, rule-effect dates and numerical capacity remain unknown. The `admission_approval_actor` field is null because admission is not approved; the user's existing approval of the four holds is unaffected.

The new [sidecar schema](schema.json) is independent of the existing catalogue schema. It uses closed, typed objects, restricts the pilot to its permitted claim types and keeps prohibited outputs empty or null. The [validator](validate_sidecar.py) additionally checks joins, exact frozen evidence projections, deterministic reproduction, approval boundaries and input integrity. The schema describes the pilot structure; the release gate deliberately limits the saved fixture to these reviewed examples. It is not an unrestricted registry for adding arbitrary arrangements.

The [assembler](assemble_sidecar.py) deterministically reproduces the fixture to standard output. The [query program](query.py) validates before answering, has no external data input or validation-bypass option, and performs no network requests, database writes or imports into the main catalogue. No browser application, web server or MCP deployment is included.

## Evidence and counting boundaries

National Cabinet's government scope remains an analyst mapping from first-minister classes, not a source-enumerated current roster. JI2 remains one plural fragment. The Basin government scope and appointment/chair rules remain tied to the inspected **1 July 2025 compilation**. No portfolio title becomes an appointment finding. The Council, Authority and Officials Committee remain distinct.

Chair and member roles may overlap. Counts describe selected records in each layer, and dependency rules are identified separately. There is no additive grand total, occupied-post headcount or fixed-seat inference. Participant jurisdictions do not receive new coverage records merely because they occur in a joint arrangement.

Observation dates, compilation dates, source updates and arrangement events retain their original meanings. They do not become role-validity dates or automatic rule-effect findings. The Directory discrepancy and continuity question remain unresolved. Source hashes protect curated local records, not unarchived remote HTML. This implementation makes no fresh retrieval or current-law claim.

## Verification and preservation

The [verification receipt](verification.json) records the regression tests, query checks, independent audits and final artifact hashes. The [preservation baseline](preservation-baseline.json) covers **504 earlier package files, 35 receipts, 469 earlier receipt artifact references and five canonical files**. The government-positions navigation note is the only existing document updated outside this new package.

All **82 regression tests pass**: 35 query tests and 47 contract, approval and preservation tests. The full release gate includes the frozen design and catalogue checks. Independent reviews and direct runs of Q1–Q6 found no unresolved blocking issues. Repeated test runs are verification repeats, not additional tests.

The main catalogue is unchanged at **675 descriptions, 279 contexts and 686 source observations**. Its existing schema, all 480 coverage cells, the continuity queue and canonical ontology are unchanged. JI1–JI4 and all seven earlier holds remain in force.

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/joint-arrangement-prototype.2026-10-12/validate_sidecar.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/joint-arrangement-prototype.2026-10-12 -p 'test_*.py'
```

## Next review

The next step is a scoped P review of JI1–JI4 using this prototype: decide which **historical rule and role descriptions** can be recommended, what unresolved links must remain empty, and which claims need further evidence. Choose an explicit source edition or as-of question before seeking currentness. Current holders need not be investigated to review historical rules.

Any admission or actual assignment/identity finding still requires separate case and application approval. A catalogue migration is optional, not inevitable; it would require its own consumer, coverage, preservation and rollback review. The frozen gaps remain open except that JM1–JM8 now have an approved and implemented bounded design response, not a blanket factual resolution. No holders, outreach, authority graph, canonical import or MCP deployment are authorized by this prototype.
