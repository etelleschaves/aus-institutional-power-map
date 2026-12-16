# Multi-domain application architecture

**Version:** 0.1.0  
**Date:** 27 September 2026  
**Status:** Approved, implemented, verified and released owner-private

## Purpose

MAW-AUS is an evidence architecture for studying Australian institutions, not a superannuation database and not a procurement database. Reform positions and procurement are the first two bounded applications of the same system. Each preserves its own population, record semantics and interpretation limits while reusing common identity, provenance, review and application controls.

The web application now exposes this model at `/domains`. The existing reform explorer remains at `/`, and the procurement explorer remains at `/procurement`.

## Six controlled layers

| Layer | Responsibility | Release condition |
| --- | --- | --- |
| Source | Preserve the public source, hash and exact locator. | A reviewer can retrieve and verify the cited material. |
| Identity | Resolve organisations, people, products and other actors to canonical records. | Alias and identifier decisions are reviewable and do not silently merge uncertainty. |
| Activity | Encode typed events and relationships with roles and validity dates. | Predicate meaning, direction and temporal bounds are explicit. |
| Assertion | Represent declared claims or descriptive metrics without turning them into causal findings. | The assertion type, confidence and interpretation boundary are visible. |
| Evidence | Link every released record to source-level or record-level evidence and review state. | Coverage and missingness can be reconciled deterministically. |
| Application | Publish a versioned, bounded read model for a concrete research question. | The application consumes a frozen read model and passes domain-specific checks. |

## Reusable application contract

The canonical registry is `06-phase3/contracts/examples/institutional-domain-registry.2026-09-27.json`, governed by `06-phase3/contracts/institutional-domain-registry.v0.1.0.schema.json`. A domain entry must declare:

- a stable domain ID, route and approval state;
- the institutional mechanism being observed;
- the bounded research question and source-defined population;
- the entity roles and canonical record types used;
- the filters and headline metrics exposed by the application;
- the snapshot date; and
- a plain-language interpretation boundary.

The site build copies this approved registry to `public/data/domain-registry.v0.1.0.json`. `app/_lib/domain-registry.ts` is the typed application adapter; the website has no second hand-maintained list of domains.

## Shared interface primitives

`app/_components/domain-ui.tsx` contains the reusable interface layer:

| Primitive | Purpose |
| --- | --- |
| `AppMasthead` | One application directory and route-aware navigation across all domains. |
| `MetricBand` | Consistent presentation of bounded population totals. |
| `FilterField` | Consistent accessible labels around domain-specific controls. |
| `RecordInspector` | A standard place to inspect the selected canonical claim, entity, relationship or event. |
| `EvidenceTrail` | A standard source-trace view with domain-appropriate claim and record variants. |

The reform and procurement applications keep their distinct analytical views. Shared components standardise evidence interaction and navigation; they do not force different institutional mechanisms into one visual or semantic model.

## Current applications

### Reform positions

- Mechanism: declared policy position.
- Population: reviewed public submissions mapped to four approved reform components.
- Core records: submission events, claims and claim evidence.
- Interpretation boundary: a declared position is evidence of what an actor said, not proof of influence, coordination or policy effect.

### Commonwealth procurement

- Mechanism: reported contractual relationship.
- Population: FY2025–26 AusTender notices linked to standing offer `SON3751667`.
- Core records: contract-award events, `PROCURES_FROM` relationships and record evidence.
- Interpretation boundary: a reported contract is not evidence of expenditure, performance, lobbying, policy influence or capture.

## Extension gate for a future domain

A future domain may be registered only after it has all of the following:

1. A source-defined population and explicit exclusion ledger.
2. Canonical identity rules and human review gates.
3. Typed events, relationships or claims with interpretation limits.
4. Record-level evidence coverage and visible missingness.
5. A versioned read model with deterministic reconciliation checks.
6. A domain application that consumes the read model without direct database access.

The implementation deliberately leaves the next domain unassigned. Selecting it is a separate research-design decision, not an architectural default.

## Runtime and deployment boundary

The public-facing site consumes frozen application projections. It does not connect directly to PostgreSQL and it does not activate the local MCP. A live HTTP or MCP deployment still requires a separately approved security and operations gate covering authentication, least-privilege credentials, rate limiting and audit logging.

## Verification contract

`scripts/verify-domain-registry.mjs` checks registry version and approval state, route and ID uniqueness, contract completeness, the fixed six-layer order, the unassigned next-domain gate, the MCP pause and exact agreement between registry metrics and both application read models. The normal production build regenerates the reform, procurement and domain-registry projections before compiling the site.
