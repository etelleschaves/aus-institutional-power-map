# Phase 3 — query service and MCP

**Status:** In progress; query, dormant local MCP, Obsidian views and multi-domain application architecture implemented  
**Updated:** 3 October 2026  
**Parent plan:** [[Australian_institutional_power_map_implementation_plan]]  
**Implementation checkpoint:** `06-phase3/query-and-mcp-checkpoint.2026-09-17.md`
**Historical application checkpoint:** `06-phase3/historical-outcomes-checkpoint.2026-09-21.md`
**Multi-domain architecture:** `06-phase3/multi-domain-application-architecture.v0.1.0.md`
**Multi-domain release checkpoint:** `06-phase3/multi-domain-application-checkpoint.2026-09-27.md`
**Appointments pilot checkpoint:** [3 October approved local overlap view complete](09-appointments-interlocks/STATUS.overlap.2026-10-03.md)
**Latest project checkpoint:** [3 October roadmap reconciliation and cross-domain linking audit](Project_checkpoint.2026-10-03.md)
**Latest local application:** [3 October shared APRA/ACCC renderer accepted](06-phase3/shared-profile-release.2026-10-03/README.md)

## Outcome

The canonical store now has one tested, domain-neutral read contract shared by command-line workflows and an MCP server. The implementation does not encode the superannuation pilot as the system boundary. It queries canonical entities, aliases, identifiers, typed relationships, events, reforms, components, claims and evidence across any populated policy domain.

The MCP is a thin interface over that contract and maintains no parallel copy of the graph.

The hosted application layer now has one approved domain registry and shared evidence-interface primitives. A `/domains` directory distinguishes the reform-position and procurement mechanisms, preserves the existing `/` and `/procurement` routes, and leaves the next institutional domain explicitly unassigned. The website continues to use frozen read models; the MCP remains unregistered and undeployed.

The third-domain appointments pilot has applied its exact approved manifest after the user's separate exact-hash confirmation. The atomic transaction created 33 people, five distinct bodies, 36 appointment events and 36 declared memberships; it resolved 113 source/review pairs and installed the bounded receipt migration with a durable receipt. All six held appointments (18 source/review pairs), both vacancies and all date/evidence caveats are preserved. The authorized local refresh exposes those records through the canonical snapshot and stable-ID Obsidian notes, alongside three refreshed existing read models. A presentation-only PDF page-link defect was corrected during that refresh. A dedicated [offline appointments browser](apps/appointments-browser/index.html) now adds a strict versioned contract, person/body/role/date filters, source and review inspection, and a separate held-row view. All 200 Python tests, seven JavaScript tests and seven browser workflow checks pass. P remains the reviewer codename; agent-assisted evidence review, actual user approval and exact application confirmation are recorded separately. No independent human signature, shared-director relationship, coordination or influence is asserted. The canonical database, prior projections, hosted application and registry are unchanged by the browser addition. MCP, HTTP and site deployment remain paused.

## Implemented operations

| Operation | Purpose |
| --- | --- |
| `search_entities` | Resolve canonical entities by name, alias or external identifier. |
| `get_entity_profile` | Return identity, temporal relationships, events and claims for any entity type. |
| `list_reforms` | Discover verified reforms with component and claim counts. |
| `get_reform_components` | Return a reform's component taxonomy, source anchors and stance counts. |
| `get_actor_positions` | Retrieve verified, evidence-backed positions with bounded filters. |
| `compare_actor_positions` | Build an actor-by-component comparison without inferring coordination. |
| `trace_claim_evidence` | Trace a claim to exact source IDs, locators, hashes and links. |
| `search_evidence` | Search archived anchor locators, paraphrases and extracted text. |
| `list_historical_product_outcomes` | Filter the verified 2021 product outcomes by result, product type, mapping confidence and current-snapshot presence. |
| `get_historical_product_outcome` | Inspect one product outcome by canonical product ID, PUI or event ID with exact result and identity evidence. |

The first seven general operations also have direct CLI commands. `search_evidence` retains the existing `evidence-search` command. The historical application adds `historical-product-outcomes`, `historical-product-profile` and `historical-outcomes-read-model` commands.

## Safety and evidence contract

- MCP tools are annotated read-only, non-destructive, idempotent and closed-world.
- Results are bounded and inputs validate limit, date, stance and comparison cardinality.
- Canonical identifiers are returned so later calls do not depend on display names.
- Relationships, components and claims default to verified canonical records.
- Claim tracing preserves evidence-source and anchor IDs, exact locators, content hashes and source links.
- Claim tracing returns successor correction lineage and exposes a superseded predecessor only when explicitly requested; normal reads remain verified-only.
- Every result carries missing-data and non-inference warnings.
- Actor-position alignment is a descriptive comparison only; it is never promoted to evidence of coordination, causation or influence.

## Verification

- Latest shared renderer: 260 Python tests pass with PostgreSQL enabled and zero skips; 32 JavaScript tests and 15 offline browser groups pass. Complete APRA/ACCC payloads have exact structural/semantic parity with their sealed originals. Every notice and reviewed appointment was checked, with 737 evidence-card renderings and 136 unique note targets across both profiles. Institution switching resets old state and preserves role/hold/empty-section semantics. Both old apps, sealed packets and all 3,285 baseline-protected files remain unchanged. [Release and agent-assisted P acceptance](06-phase3/shared-profile-release.2026-10-03/README.md).
- Latest approved ACCC profile and two-pilot assessment: 244 Python tests pass with PostgreSQL enabled and zero skips; 24 JavaScript tests and six offline browser scenario groups pass. All 18 notices and 13 reviewed Commission appointments were inspected, with 385 evidence-card renderings and 92 unique record-note targets checked. Two Commission holds remain excluded; associate roles remain distinct. APRA's application and prior sealed packets are unchanged, as are the 3,285 baseline-protected files. [Release, P acceptance and reuse assessment](06-phase3/accc-profile-release.2026-10-03/README.md).
- Latest approved APRA-only profile: 228 Python tests pass with PostgreSQL enabled and zero skips; 18 JavaScript tests and six offline browser scenario groups pass. All ten procurement notices and four separate Board rows were inspected, with 352 evidence-card renderings and 46 unique record-note targets checked. Its two historical relationships/two events remain distinct from the honest empty 2026-position section and non-canonical Board-review navigation. All 3,285 protected baseline files remain unchanged. [Local release and agent-assisted P acceptance](06-phase3/apra-profile-release.2026-10-03/README.md).
- Latest roadmap/linking audit: ten dedicated audit tests pass against the unchanged 1 October snapshot. The 372 primary entities comprise 38 appointment people/bodies, 320 procurement participants and 14 position claimants. There are no primary exact-ID intersections or direct canonical relationships between those populations. APRA is the one procurement entity also present in historical reform context; its board-parent reference remains non-canonical review metadata. This task did not rerun the historical full application suite or implement a profile. [Audit](06-phase3/cross-domain-audit.2026-10-03/Cross_domain_link_audit.md).
- Latest approved local overlap view: 216 Python tests pass with PostgreSQL enabled and zero skips; 13 JavaScript tests pass, including 25 cross-runtime agreement cases. Seven analytical and seven baseline browser workflow groups pass; the expanded regression checks all 42 occupied rows, 144 date boundaries, 130 row-evidence cards and 110 canonical note targets. All 95 frozen inputs, 3,193 generated notes plus their manifest, and protected research notes remain unchanged. [Acceptance checkpoint](09-appointments-interlocks/STATUS.overlap.2026-10-03.md).
- Initial local appointments browser (historical): 200 Python tests passed with PostgreSQL enabled and zero skips, plus seven JavaScript tests and seven offline browser workflow checks. All 110 applied targets and 298 evidence links reconciled; 95 frozen input files, all 3,193 existing generated notes and protected research notes were unchanged. Desktop/mobile layouts were inspected. [Verification](apps/appointments-browser/verification/test-verification.json).
- Latest local refresh: 189 tests pass with PostgreSQL enabled and zero skips, including five PDF-link regressions. All three refreshed read models validate, all 110 appointment target notes and 298 evidence links were checked, six holds remain excluded, and researcher notes and canonical data are unchanged. The approved application receipt remains valid. Earlier test totals below describe historical milestones.
- 95 tests pass with PostgreSQL enabled, including corpus QA, blind-packet integrity, approved APRA historical product/result safeguards, the historical read-model schemas, procurement scope and adapter controls, post-approval decision-drift rejection and non-destructive claim correction on both backends.
- The suite includes a real MCP STDIO initialize/list/call exchange.
- SQLite query tests cover alias and identifier resolution, as-of filtering, reform discovery, position filters, comparison classifications, evidence tracing and invalid-input rejection.
- An isolated PostgreSQL schema runs the same query contract and normalizes dates identically.
- The canonical PostgreSQL corpus returns one current mapped reform, four components, 51 verified claims and exact source tracing for a sampled claim.
- The refreshed Obsidian export contains 3,193 uniquely named and internally linked generated notes from canonical snapshot `764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483`. Existing historical-outcome, continuity and procurement application views remain available. Regeneration is deterministic and preserves researcher-owned files.
- The explorer `0.2.0` read model validates against its JSON Schema and matches the existing application on actor IDs, claim IDs and the 14/51/4/57 aggregate counts.
- The historical-outcomes `0.1.0` read model validates against its JSON Schema and reports 80/67/13/4/41/39/74/6 canonical totals with 207 linked evidence anchors.

## Stable-ID Obsidian views

The current vault projection is at `07-obsidian/generated/`. It contains 535 entity notes, 1,160 typed-relationship notes, 1,162 event notes, four reform-component notes, 51 claim notes, 271 evidence-source notes, seven index notes and three application views. The [Obsidian navigation](07-obsidian/README.md) links directly to the five appointment bodies. Reform entity pages retain their component, position, event and reform-scoped relationship sections.

Generated notes include the canonical snapshot date and SHA-256 and link to protected companion-note names under `07-obsidian/research-notes/`. The exporter never treats free-form commentary as canonical evidence.

## Explorer integration boundary

`system/src/power_map/read_models.py` now composes both the reform-position `0.2.0` response and the historical-outcomes `0.1.0` response from canonical query operations. Checked schemas and examples are under `06-phase3/contracts/`.

The current local reform-position, historical-outcome and procurement payloads are at [local-refresh.2026-10-01](06-phase3/local-refresh.2026-10-01/README.md), with a common snapshot hash. Earlier examples and the hosted release remain frozen; refreshing these local files did not redeploy the site or change the domain registry.

The [appointments browser](apps/appointments-browser/README.md) has its own bounded `0.1.0` contract and an offline read model derived from that same snapshot. It is a standalone local application, not a new hosted route or registry entry.

The [APRA institutional profile](apps/institutional-profile/README.md) adds a separate APRA-only `0.1.0` contract and offline page using the same frozen basis. It composes exact-ID historical reform and procurement records, states the absence of matching verified 2026 claims, and keeps the distinct Executive Board under explicitly non-canonical review-context navigation. It changes neither the appointments browser nor the hosted routes, domain registry or MCP tools. The [successor authorization](06-phase3/apra-profile-approval.2026-10-03.json) and [P implementation acceptance](06-phase3/apra-profile-release.2026-10-03/P_acceptance_review.md) are separate; the optional ACCC comparator was deferred at that release and is authorized separately below.

The prior agent-assisted P acceptance review and [proposed shared-appointee overlap specification](06-phase3/appointments-overlap-specification.v0.1.0.proposed.md) are preserved as history. The user's subsequent [D1–D8 approval](06-phase3/appointments-overlap-approval.2026-10-01.json) authorized local implementation. Browser version 0.2.0 now includes **Shared appointees — declared term overlaps**, a person-by-body matrix, pair-specific timeline and exact backing-record evidence. Its strict derived contract and Python/JavaScript queries return two people and two body pairs on the snapshot date. These are non-canonical intersections of declared terms, not proven concurrent service or influence. P-01 is closed: only sentinel-bearing holds receive the 2099-specific warning. The [successor P acceptance](09-appointments-interlocks/review/outputs/overlap-implemented.2026-10-01/P_overlap_acceptance_review.md) is explicitly agent-assisted. No holds were released, canonical records changed or deployment performed.

The owner-private hosted site now publishes three frozen-read-model routes: the reform explorer at `/`, the domain directory at `/domains` and the procurement explorer at `/procurement`. The release is recorded in `06-phase3/multi-domain-application-release.2026-09-27.json` and is backed by a versioned registry that keeps each domain's mechanism and interpretation boundary distinct.

The separately approved [ACCC local profile](apps/accc-institutional-profile/README.md) adds an 18-notice procurement view and 13 reviewed appointments to the distinct Commission arrangement, with six Associate members retaining their role qualifiers and two held rows excluded. Empty reform/position sections remain corpus-bounded. Its [successor approval](06-phase3/accc-profile-approval.2026-10-03.json), agent-assisted P row review and [APRA/ACCC reuse assessment](06-phase3/accc-profile-release.2026-10-03/README.md) are complete. Shared styling/helpers are reused without changing APRA; a shared-renderer successor is recorded below. Neither local profile changes hosted routes, canonical records or deployment status.

The [shared institutional profiles app](apps/institutional-profiles/README.md) now provides one offline renderer and explicit APRA/ACCC adapters. Its strict envelope preserves both source payloads losslessly, and its selector does not combine records or totals. [Successor authority](06-phase3/shared-profile-approval.2026-10-03.json), semantic parity, row-by-row browser checks and agent-assisted P acceptance are recorded in the [sealed local release](06-phase3/shared-profile-release.2026-10-03/README.md). This adds no MCP operation, hosted route, source population or canonical relationship. Unsupported institutions remain not assessed rather than being shown as zero.

Hosted Sites cannot open a raw local PostgreSQL connection, so switching any application from its frozen snapshot requires a separately deployed, authenticated HTTP query boundary. MCP and HTTP deployment remain paused pending explicit approval.

## Remaining Phase 3 gates

1. Add least-privilege database credentials, authentication, rate limiting and audit logging before any remote or multi-user HTTP deployment.
2. Decide which consequential query/export actions require durable query logs.
3. Add typed multi-edge path queries only after a concrete research question justifies their semantics and bounds.
4. Connect the Reform Position Explorer to the live query contract after the authenticated HTTP/MCP deployment gate is approved; its current release intentionally remains a frozen-snapshot application.
5. Activate or deploy the MCP only after explicit user approval. The implementation and configuration template remain local and unregistered.
6. Reconcile the remaining 11 held procurement source proposals through a separately reviewed successor. The 1,023 included contract events and 1,019 relationships are already canonical; their refreshed local read model keeps the held population separate.
7. APRA, ACCC and the separately approved shared offline renderer are complete. Broader institution populations, new mechanisms and entity types still require reviewed adapters and explicit scope; the two-regulator implementation does not validate the whole national model. Do not treat APRA's historical mandate as a 2026 submission stance, contextual body parents as canonical edges, associate members as full commissioners, or the three Treasury-labelled IDs as one institution. Treasury reconciliation and the full Phase 4 research workflow remain open.

The local STDIO MCP is ready for trusted research use. Phase 3 is not marked complete because the implementation plan includes authentication and operational controls for broader deployment.
