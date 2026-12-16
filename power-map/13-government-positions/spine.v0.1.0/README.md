# Australian government position spine

5 October 2026 · Local research proposal v0.1.0 · Offices first; holders later

## What is now built

This is the first populated ontology for publicly knowable Australian government positions. It supports the power map's question, **which offices can exercise which kinds of institutional power?** The first step is to identify positions independently of their occupants. Authority, appointments, resources and decisions can then be attached as separately evidenced records.

The package contains 211 analytical role templates in 20 families, 42 identifiable position examples and four unenumerated position pools. The examples cover Commonwealth offices, all six states, ACT, NT and one NSW council. There are 55 official source references/routes: 44 HTML pages read, seven discovery-only routes and four unavailable routes. Every position example uses read content.

**This is a broad ontology and an illustrative seed register, not a census of every government position.** No denominator establishes national completeness. Some templates are still research questions, especially diplomacy and public-service institutions. All position identities and classifications remain provisional and unreviewed. Current existence, vacancy and legal powers have not been certified.

The user selected offices first. No holder names or tenures have been collected into the catalogue. No email, form submission, telephone call or other outreach is part of this work.

## Read the package

- [Role taxonomy](Role_taxonomy.md): all 211 templates, grouped by family.
- [Office seed register](Position_seed_register.md): the 46 sourced examples and their limitations.
- [Source and coverage map](Source_and_coverage.md): inspected sources, leads, retrieval failures and next coverage targets.
- [Machine-readable catalogue](catalog.json): types, source references, institutional contexts, positions and coverage cells.
- [JSON Schema](schema.json), [validator](validate.py) and [tests](test_validate.py).
- [Acceptance and review record](Review_and_acceptance.md): what is mechanically checked and what still requires substantive review.

## The model

| Layer | Meaning | Example | Must not be mistaken for |
| --- | --- | --- | --- |
| Role type | A reusable analytical category | Chief Justice | Proof that a particular court has this office |
| Identifiable position | A publicly described, institution-scoped position | Chief Justice of the High Court of Australia | Its present occupant, full powers or legal establishment history |
| Position pool | A bounded group whose individual places have not been identified | Other High Court justices | One office, a capacity count, or invented Justice 1 / Justice 2 seats |
| Institutional context | The body or arrangement a source associates with a position | Federal Court of Australia | A verified employer, legal organisation identity or direction relationship |
| Jurisdiction/scope | The governmental or territorial context | NSW; Albury local-government area | A reporting hierarchy |
| Evidence | Source, access state and position-specific locator | Constitution chapter or directory field | Approval, permission to archive, or proof of every power |

Australia's national scope container is `AUS`; Commonwealth government is `AU`. States and Commonwealth sit under the national scope container. These are local project codes. A parent link means scope containment, **never superiority or control**. The special-territory placeholders have no office examples yet.

The schema supports several function facets per position. It does not impose one exclusive legislative/executive/judicial tree. A parliamentary place and a ministerial office remain separate even if one person later occupies both. Court administration is separate from adjudication; tribunals need their own legal assessment. Independent oversight is a function, not an invented universal fourth branch.

### Offices, jobs and appointments

The Federal Court publishes organisational titles separately from formal appointments. This motivates keeping an organisational job distinct from the statutory capacities it may carry. The combined CEO/Principal Registrar title is therefore one provisional organisational-position example with two role-type tags, not two inferred employees. Its underlying appointments have not yet been decomposed. [Federal Court registrar structure](https://www.fedcourt.gov.au/about/registrars/current)

A salary grade or classification is not a unique position. Nor is a job advertisement a complete staffing establishment. Classification and assignment of duties must remain separate from identity and occupancy. [APSC guidance](https://www.apsc.gov.au/working-aps/hr-practitioners/recruitment-aps/recruiting/selecting/assignment-duties-within-aps-agency)

### Identity and time rules

1. Local `gpo-` and `gpb-` IDs are immutable within this research package. Do not regenerate them from names or row order, renumber them, or reuse deleted IDs. They are **not canonical entity IDs**.
2. Preserve the published title and institutional context. Merge only after an evidence-based identity decision; title resemblance is not enough.
3. For fungible places, retain a pool unless sources identify persistent seats. Electoral divisions, wards, appointment classes and terms require explicit source evidence. Pool splits must be recorded without pretending old aggregate IDs were individual offices.
4. Acting, temporary and ex officio arrangements are future appointment/occupancy attributes. They do not automatically create new permanent offices. A role template such as a temporary chair is a research category, not an asserted additional substantive office.
5. Renaming, transfer, abolition, recreation, split and merger require a continuity decision. A renamed department does not automatically rename or preserve every position.
6. `observed_on` is the research date. `valid_from` and `valid_to` are unknown in these seeds; neither a retrieval date nor a blank date establishes legal currency or perpetual existence.
7. Not listed does not mean vacant, abolished or secret. This version deliberately keeps current and vacancy status `not_assessed`, capacity null and every position `unreviewed`.
8. The optional Cabinet Secretary description is explicitly marked conditional; the catalogue does not claim the position is continuously filled.

Later schema versions should add dated labels and institutional attachments, source publication/effective dates, stable external position identifiers, separate legal appointments and explicit continuity decisions. They are designed requirements, not implemented capabilities of this seed release.

## Scope and boundaries

Include constitutional and vice-regal positions; parliamentary members and machinery; political executive and public political staff; civil service leadership and published operational posts; courts and registries; tribunals; regulators and integrity offices; boards and government enterprises; publicly disclosed defence/security offices; diplomatic posts; local government; public institutions; and joint or temporary arrangements.

“Every possible position” is an open-ended target. Published organisational jobs change, and many individual staff posts are not publicly enumerated. Use generic role templates where only a class is known; create an identifiable position only when public evidence distinguishes it. The catch-all published-position template prevents novel roles from being forced into an inaccurate category, but does not excuse unsourced records.

Government funding, public relevance, a statutory origin or AGOR inclusion alone does not settle whether all posts in a body belong in this government spine. Public universities, land councils, jointly governed institutions, government companies and delegated private bodies need explicit boundary decisions. Traditional/community leadership is not automatically a government office. Private party organisations, NGOs, contractors and lobby firms remain in the wider power map unless a specific public role is established.

Only openly available official records are used in this pass. Do not seek unpublished security roles, infer sensitive organisational detail, or collect personal contact details. A publicly readable source is not automatically licensed for byte archiving or redistribution.

### Jurisdiction exceptions already represented

- ACT combines territory and local-government functions; do not generate an ordinary municipal council from the state template. [ACT Assembly structure](https://www.parliament.act.gov.au/functions/tru/about-us)
- State chamber names and unicameral/bicameral structures are retained in source notes. A dedicated unicameral Assembly-member template avoids describing every MLA as a lower-house member.
- Jervis Bay is separately tracked from ACT and from external territories. The seven external-territory placeholders are Christmas Island, Cocos (Keeling) Islands, Norfolk Island, Ashmore and Cartier Islands, Coral Sea Islands, Heard Island and McDonald Islands, and Australian Antarctic Territory. No identical government structure is assumed across them. [Federal Register territory guide](https://www.legislation.gov.au/help-and-resources/understanding-legislation/territories)
- Local titles vary: WA's published guidance distinguishes mayors, shire presidents, councillors and CEOs. The templates preserve these differences. [WA local-government guide](https://www.wa.gov.au/organisation/local-government/introduction-local-government)

## Compatibility with the existing power map

The frozen canonical ontology remains **v0.3.0**, unchanged. Its existing `office`, `organisation`, `person`, `arrangement` and `place` concepts are the intended integration foundation.

This package is a proposed extension, not a competing canonical release. Its additional fields are local research fields and cannot be pasted into the strict canonical entity schema. No canonical entities or relationships were created, no PostgreSQL migration ran, and no MCP was deployed.

Before integration:

- Reconcile each institutional context and position against existing canonical identities. A context label is not yet a legal-organisation identity.
- Decide how role taxonomy, position pools, organisational jobs, temporal labels and membership bases are represented.
- Use `HOLDS_OFFICE` only when the later person/tenure evidence is reviewed. A pool is not a valid substitute for a particular office.
- Use `APPOINTS` only for evidenced exercise of appointment authority. Nomination, recommendation, selection, employment and ex officio membership are not synonyms.
- Do not infer reporting, control, appointment power or ministerial direction from portfolio placement, office title or website layout.
- Review any schema/predicate change through the project's release process. Identity approval and exact apply authorization remain separate steps.

Hash checks cover the glossary, controlled vocabulary, entity schema, relationship schema and release manifest. The validator checks these files against the before-work hashes.

## Population sequence

| Pass | Work | Exit condition |
| --- | --- | --- |
| 1. Body universe | Reconcile Commonwealth Directory / AGOR / PGPA bodies; map state agencies, parliaments, courts and councils | Dated source universes with inclusion rules and dispositions; bodies not mistaken for positions |
| 2. Stable public offices | Populate presiding offices, chief judicial offices, vice-regal offices, executive heads and agency heads across all jurisdictions | Position-level locators and reviewed identity for each row; unresolved and historical cases retained |
| 3. Membership and governance | Enumerate electoral-division places, chamber/committee pools, boards, tribunals and public advisory posts | Evidenced cardinality basis; no invented permanent seats; ex officio and overlapping roles distinguished |
| 4. Public organisational positions | Expand official charts, annual reports, establishment disclosures and role descriptions into regional, professional and frontline posts | Distinct post IDs where public; categories/pools where only aggregate information exists |
| 5. Authority and lifecycle | Add instruments, appointment mechanisms, delegations, reporting scope, independence and machinery-of-government changes | Claim-specific dated evidence; no authority inherited from a generic title |
| 6. Occupants and applications | Add reviewed tenure records; build search, structure comparison and change detection; consider read-only MCP separately | Explicit approval, privacy controls and canonical mapping; no deployment implied by this document |

The next practical batch should enumerate the **Commonwealth body universe and its publicly identified leadership/governance positions**, with a parallel, bounded all-jurisdiction stable-office register. This is a path toward national coverage, not a return to a superannuation-only pilot. No outreach is needed: retrieval failures remain visible while other public sources are researched.

Do not report a national completion percentage. A future completion claim must name the exact universe, source edition/date, denominator, inclusion rules and exclusions. Completing one leadership webpage does not establish full agency-position coverage.

## Run validation

From the MAW-AUS workspace root, using the existing project environment:

```sh
power-map/system/.venv/bin/python power-map/13-government-positions/spine.v0.1.0/validate.py
power-map/system/.venv/bin/python -m unittest discover -s power-map/13-government-positions/spine.v0.1.0 -p 'test_*.py' -v
```

The checks are local and read-only. They do not open a database, fetch web pages, send messages or approve records. Test success cannot prove that an evidence locator truly supports a claim; that remains a row-by-row research/review task.
