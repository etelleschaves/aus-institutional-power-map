# Multi-domain application checkpoint

**Date:** 27 September 2026  
**Status:** Implemented, verified and deployed owner-private  
**Architecture:** `multi-domain-application-architecture.v0.1.0.md`  
**Machine-readable release:** `multi-domain-application-release.2026-09-27.json`

## Outcome

The hosted MAW-AUS application is now a multi-domain institutional-power surface rather than a single-purpose reform explorer. The release adds a domain directory at `/domains`, preserves the approved reform explorer at `/`, preserves the approved procurement explorer at `/procurement`, and gives both applications the same navigation, metric, filter, inspector and evidence-trail primitives.

The next institutional domain remains explicitly unassigned. No MCP was activated, registered or deployed.

## Implemented controls

- A versioned domain-registry schema and approved canonical registry now describe each application's mechanism, question, population, records, filters, metrics and interpretation boundary.
- The site projection is generated from that registry during both development and production builds.
- Fourteen registry checks reject duplicate IDs or routes, incomplete domain contracts, application-metric drift, a preselected next domain or an MCP state other than `paused`.
- Reform and procurement use shared interface primitives while retaining their separate domain-specific analysis views.
- The site remains a frozen-read-model consumer with no direct PostgreSQL access.

## Verification

| Check | Result |
| --- | --- |
| Domain-registry verification | 14/14 pass |
| Procurement-projection verification | 18/18 pass |
| TypeScript typecheck | Pass |
| ESLint | Pass with no warnings |
| Production build | Pass; `/`, `/domains` and `/procurement` compiled |
| Local route checks | HTTP 200 for all three routes and the registry projection |

During implementation, the draft registry's reform evidence count was found to be `59` while the canonical reform projection contained `57`. The registry was corrected and the new metric-agreement check now prevents recurrence.

## Release

- Source commit: `fd3e35e08d188d16365b6dabf6077516c6373864`
- Sites version: `4`
- Deployment: `REDACTED_DEPLOYMENT_ID`
- Live URL: `https://example.invalid`
- Access: owner-private; existing audience preserved

## Remaining boundary

The architecture is ready to accept another institutional domain, but it does not decide which one. That selection should be made against a research question, source availability, identity workload and evidentiary risk. A live query service or MCP remains a separate security and operations decision.
