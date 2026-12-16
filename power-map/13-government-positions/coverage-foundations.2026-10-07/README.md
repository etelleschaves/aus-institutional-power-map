# Coverage and position identity foundations

7 October 2026 · Local research protocol · Offices first

The whole-spine checkpoint identified a measurement problem: a sampled domain is not a complete institution, and an empty cell does not prove that a government ought to have a particular office. This package implements a separate coverage layer, dated-universe rules, a traceable open-issue queue and position-identity safeguards. It does not alter any inherited description or approve legal identity.

The first application is [population batch sixteen](../population-batch-16.2026-10-07/README.md): a dated Commonwealth ministry-title universe and three selected parliamentary committees. Its evidence and pending proposals are held separately from this frozen baseline.

## What is implemented

| Component | Result | Boundary |
| --- | --- | --- |
| [Research protocol](protocol.json) | Twelve identity rules, source-time semantics, universe rules and release gates | Local research controls, not a canonical ontology release or legal conclusion |
| [Applicability ledger](applicability-ledger.json) | One row for each of the 480 inherited cells, all initially unassessed | Historical sampled/route-only/not-surveyed statuses preserved separately; no absent-office or inapplicability inference |
| [Four universe ledgers](universe-ledgers.json) | Institutions, units/sites, office/membership classes and published positions kept distinct | Only the inherited 197-row Commonwealth body index is linked initially; other ledgers are empty, not claims of no coverage |
| [Deferred triage](deferred-triage.json) | 19 explicit selection records, six nested SA questions and 20 other named issue groups routed for further work | Heterogeneous overlapping units, not 45 missing offices; none resolved by this protocol |
| [Deterministic builder and checker](build_foundations.py) | Regenerates the four JSON artifacts to stdout and checks saved objects against their recorded inputs | No network, database, deployment or source-file writes |
| [Tests](test_foundations.py) | Positive, provenance and mutation checks | Passing tests does not establish substantive truth or P's approval |

The exact source objects, overlaps and older superseded notes remain in the [checkpoint's deferred audit](../coverage-checkpoint.2026-10-07/Deferred_research.md). No pending title was silently normalised or removed.

## Keep the questions separate

Research status asks whether this project has inspected and represented anything in a cell. Applicability asks whether a particular function or institutional arrangement belongs in that scope. Identity asks whether two descriptions refer to the same office. Currentness asks when a description is operative. None answers the other automatically.

The applicability vocabulary is unassessed, applicable, functions represented elsewhere, structurally inapplicable, and unresolved. This baseline sets every cell to unassessed. A later non-unassessed proposal needs a precise boundary, substantive official evidence, a rationale and a review status. A source failure is not enough. No cell becomes inapplicable merely because it has no positions, and no broad domain becomes fully applicable merely because one role exists.

Later batches append applicability observations without rewriting the baseline. Batch sixteen proposes applicability only for its selected executive-title categories and committee roles in Commonwealth scope. Both proposals remain pending; there is no automatic last-observation-wins approval rule. Historical statuses and national denominators remain unchanged.

## Define a source universe before counting it

Every proposed universe must name its jurisdiction, edition, counting unit, source and observation dates, inclusion rule, exclusions and extraction scope. Source rows must reconcile to addition, reuse, duplicate, deferral or exclusion. A complete transcription can coexist with deferred roles and uncertain institutional completeness.

The four ledger kinds deliberately separate:

1. Principal institutional contexts, such as rows in one Directory edition.
2. Internal units and service sites, which are not automatically independent bodies or employers.
3. Published office or membership classes, which do not establish people or permanent seats.
4. Publicly distinguished position descriptions, which are not necessarily a full staffing establishment.

The existing Commonwealth index remains a bounded 197-label universe observed on 5 October: 47 rows linked to sampled descriptions and 150 not started at position level. Its source publication and effective dates are not inferred from the observation date. No later ministry list replaces it; ministry titles are a different unit.

The pilot's 83 observed ministry labels are a separate office-label universe. Its nine chosen committee role categories are an analyst sampling budget, not an official committee universe. These figures cannot be combined into a national completion rate. [Pilot universe](../population-batch-16.2026-10-07/ministry-universe.json) and [committee sample](../population-batch-16.2026-10-07/committee-sample.json).

## Position identity rules

The [protocol](protocol.json) makes the existing spine's boundaries explicit:

- Preserve immutable local IDs, historical evidence and exact published titles. Similar wording supplies a candidate identity question, not a merge decision.
- Keep portfolio, chamber, committee, site and provider context separate from role title and legal-organisation identity.
- Separate an office, organisational job, statutory capacity, membership class, appointment and person. Several titles attached to one source row do not mean several people.
- Keep compound titles intact unless the source actually distinguishes separate roles. Conversely, do not merge separately printed titles merely because the same unnamed person appears alongside them.
- Use bounded pools when persistent individual places are not publicly distinguished. Do not invent numbered seats or infer headcount/capacity from a roster.
- Preserve acting, interim, honorary, ex officio and other qualifiers. Do not strip a qualifier to manufacture an unqualified permanent office.
- Record proposed renaming, transfer, split, merger, abolition or recreation with before/after evidence and alternatives. Require a separate substantive continuity decision.
- Never infer powers, reporting, appointment, employment or control from titles, portfolios, website layout or scope-parent links.

These rules permit provisional, source-backed local descriptions. They do not pre-approve every taxonomy extension or government-boundary choice. Existing classification and identity remain analyst-proposed and unreviewed. The [original model](../spine.v0.1.0/README.md) continues to govern the distinction between a descriptive spine and an authority graph.

## Source dates and continuity

| Date or event | Meaning | Does not establish |
| --- | --- | --- |
| Observed on | When the researcher inspected the page | Publication, legal commencement or current establishment |
| Document as at | The period/date the source says it describes | Each office's creation or uninterrupted existence |
| Publication or page update | A source publication/maintenance event | Role validity, appointment or occupancy |
| Claim-specific effective date | Legal/administrative effect supported by an instrument or other suitable evidence | Every associated office's continuity |
| Electoral use event | The election/event at which a boundary edition applies | The same date as announcement, determination or enrolment use |

Unknown values stay null. A scheduled future determination stays planned until evidence establishes completion. The batch-sixteen [source-time sidecar](../population-batch-16.2026-10-07/source-temporality.json) implements these distinctions without changing the catalogue schema or filling position-validity fields.

A continuity proposal must identify the before/after descriptions, proposed relationship, dated evidence, alternatives, review status and reviewer decision. The allowable analytical relations are same office renamed, scope changed, split, merged, abolished, new office, concurrent capacity or unresolved. This package applies none of these decisions. Shadow-role taxonomy and House division-linked membership design are explicitly [pending proposals](../population-batch-16.2026-10-07/Identity_and_time_review.md), not new seats or resolved identities.

## Approval and preservation boundaries

Source-backed local description, substantive identity review, canonical reconciliation, exact apply authorisation, holder research and MCP deployment are separate gates. The user's instruction to proceed authorises this local implementation and population work; it does not approve every pending identity proposal. No outreach is permitted.

All 15 prior population/seed snapshots and the coverage checkpoint are preserved. This package records exact input hashes. The area navigation README may point to new work, but frozen artifact and research hashes must not be refreshed merely to hide a change. [Verification](verification.json).

From the workspace root:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/coverage-foundations.2026-10-07/build_foundations.py --check
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/coverage-foundations.2026-10-07 -p 'test_*.py'
```
