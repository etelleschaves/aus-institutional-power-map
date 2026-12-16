# Query Service and MCP Implementation Checkpoint

**Date:** 17 September 2026  
**Milestone:** Domain-neutral read-only query contract and local Power Graph MCP  
**Status:** Implemented and verified locally

## Delivered

The system now has a single read path in `system/src/power_map/queries.py`. It is used by seven new CLI commands and eight MCP tools. Superannuation-specific organisations and the 2026 performance-test reform are data in this architecture, not special query types or hard-coded system assumptions.

The MCP implementation is in `system/src/power_map/mcp_server.py`. It connects to PostgreSQL through `POWER_MAP_DATABASE_URL`, optionally uses `POWER_MAP_DATABASE_SCHEMA`, and can use `POWER_MAP_DB` for the SQLite execution mirror. STDIO is the default transport. Streamable HTTP is restricted by the command to loopback for local development.

## Verification evidence

- All 61 automated tests pass with `POWER_MAP_TEST_DATABASE_URL=postgresql:///maw_aus_phase1_verify`.
- The new tests run the query contract on SQLite and PostgreSQL.
- A real MCP client initialized the STDIO server, listed all eight tools and called reform discovery, entity profiling and evidence tracing.
- Canonical PostgreSQL smoke tests returned:
  - Australian Treasury through the alias `Treasury`;
  - the 2026 performance-test reform with four components and 51 claims;
  - verified actor positions with claim and component IDs;
  - an Actuaries Institute claim linked to its archived source, content hash and exact PDF page locator.

## Controls retained

- verified-record defaults;
- bounded result sets and comparison cardinality;
- ISO-date validation for temporal queries;
- exact stable IDs in every follow-up path;
- source and anchor IDs in evidence results;
- explicit missing-data and non-inference language;
- no write tools and no independent MCP data store.

## Activation boundary

`system/mcp.config.example.toml` is a ready local configuration template. It has not been copied into the user's active Codex settings automatically. That activation is a user-level configuration decision, separate from implementing and verifying the server.

Remote deployment remains intentionally blocked on authentication, authorization, TLS, rate limiting, audit logging and least-privilege database access.
