# Source inventory

**Inventory version:** 0.1.0  
**Snapshot date:** 17 September 2026  
**Machine-readable inventory:** `source-inventory.v0.1.0.json`

## Purpose

This is the initial source-family register. It records what a source can establish, how it should be acquired and whether it defines a completeness universe.

A source's authority depends on the claim. A consultation page is authoritative about the consultation dates and documents received; it is not proof that a submitter influenced the outcome.

## Evidence tiers

- **Tier 1:** law, official registers, parliamentary and judicial records, statutory disclosures, procurement and grant records, audited reports.
- **Tier 2:** official institutional pages, governance disclosures, consultation submissions and public statements.
- **Tier 3:** independent journalism, scholarship and specialist datasets used for discovery, context or corroboration.

## MVP sources

### Superannuation pilot

- Treasury's 2021 regulations consultation and 2022 review.
- The 2021 bill explanatory memorandum and made legislation.
- APRA's current RSE register, the identifier-bearing 30 August 2021 MySuper register, fund statistics and annual performance-test results.
- Treasury's 2024 and 2026 performance-test consultations.
- Relevant FWC records where default-fund or registered-organisation relationships enter the pathway.

### Institutional backbone

- PGPA bodies list.
- Australian Government Organisations Register.
- Australian Government Directory and official appointment pages.

### Second engineering subgraph

- AusTender.
- Management Advisory Services Panel records.
- GrantConnect where grants intersect the selected actors.

## Completeness semantics

A source may declare a coverage universe only for the population it officially describes at a specified date. Examples include active PGPA bodies, AGOR records, registered organisations or APRA-regulated superannuation institutions.

Each ingest must classify every source record as:

- matched to a canonical entity;
- unmatched and awaiting review;
- deliberately excluded with a reason;
- source error or withdrawn record.

## Acquisition rules

- Record retrieval time before parsing.
- Preserve the original source identifier and legal name.
- Archive a content snapshot only when technically and legally appropriate.
- Otherwise retain URL, metadata, retrieval date and a stable evidence anchor.
- Hash archived bytes rather than normalized extracted text.
- Never treat a search-result page as the canonical source.
- Detect and report source-schema changes.

## Known gaps for later inventories

- state and territory appointment, procurement and lobbying systems;
- ASIC company and officeholder extracts with licensing/cost decisions;
- ministerial diaries and sponsored-pass records;
- private-company ownership sources;
- planning, council, PHN and regional-governance registers;
- reliable historical snapshots for pages that change in place.
