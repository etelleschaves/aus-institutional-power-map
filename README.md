# Australian Institutional Power Map

An evidence-backed research repository and bitemporal knowledge graph mapping formal institutional authority, public procurement, statutory appointments, and reform positions across Australia’s Commonwealth, state, territory, and local tiers.

Rather than assigning composite "power scores" or inferring coordination from network proximity, this project models **explicit institutional mechanisms**—separating offices from officeholders, statutory authority from observed exercise, and documented facts from analyst hypotheses—with primary-source anchors for every claim.

## Repository contents

- **Strategy & checkpoints**
  - [Implementation plan](Australian_institutional_power_map_implementation_plan.md) — product principles, data model, delivery phases, and risk controls.
  - [Original seed register & research agenda](<Australian_institutional_power_map to provide.md>) — initial institutional landscape and priority subgraphs.
  - [Broad project checkpoint (20 Oct 2026)](power-map/Project_checkpoint.2026-10-20.md) & [Handover baseline (2 Nov 2026)](power-map/Project_handover_dot_zbr.2026-11-02.md) — synthesis of canonical data, the 675-row government-positions spine, and accepted research dispositions.
- **Governance, ontology & validation (`power-map/00-governance/` to `04-validation/`)**
  - [Project charter](power-map/00-governance/Project_charter.md), [assertion & evidence policy](power-map/00-governance/Assertion_and_evidence_policy.md), and [identity & review workflow](power-map/00-governance/Identity_and_review_workflow.md).
  - [Canonical glossary](power-map/01-ontology/Canonical_glossary.md), frozen ontology `v0.3.0`, controlled vocabulary `v0.2.0`, JSON schemas, and double-coding validation packets.
- **Domain research & case packets (`power-map/05-phase2/` to `14-article-lens/`)**
  - Bounded research across superannuation performance-test reforms, AusTender Commonwealth procurement (`SON3751667`), Treasury-portfolio appointments and declared-term overlaps, housing & planning, institutional explanations, government positions, and [Article Lens v0.2](power-map/14-article-lens/v0.2/README.md).
- **Canonical data pipeline & dormant MCP (`power-map/system/`)**
  - PostgreSQL canonical store, SQLite execution mirror, reproducible ingestion adapters, non-destructive claim corrections, deterministic exports, and a read-only local MCP server. See [power-map/system/README.md](power-map/system/README.md).
- **Interactive offline applications (`power-map/apps/`)**
  - Self-contained local HTML readers requiring no server or database: [Institutional Atlas](power-map/apps/institutional-atlas/README.md), [Article Lens](power-map/14-article-lens/v0.2/README.md), [Decision Case Workbench](power-map/apps/decision-case-workbench/README.md), [Institutional Profiles (APRA/ACCC)](power-map/apps/institutional-profiles/README.md), and [Appointments Browser](power-map/apps/appointments-browser/README.md).
  - Next.js explorer prototype under `power-map/apps/reform-position-explorer/`.

## Getting started

- **Browse the research:** Read Markdown files directly on GitHub or open the repository root as a vault in [Obsidian](https://obsidian.md/).
- **Explore the offline apps:** Open any standalone prototype (e.g. `power-map/apps/institutional-atlas/index.html` or `power-map/apps/article-lens/index.html`) directly in a desktop browser.
- **Run the data system locally:** Copy `power-map/system/.env.example` to `power-map/system/.env` and follow [power-map/system/README.md](power-map/system/README.md).
- **Run the Next.js explorer:** Change into `power-map/apps/reform-position-explorer/`, install dependencies (`npm install`), and start the local development server (`npm run dev`).

## Data, provenance & boundaries

All cited sources are publicly available official publications—primarily Commonwealth and state legislation registers, AusTender, APRA, ACCC, annual reports, consultation releases, and official government directories. No credentials, private databases, or restricted scrapes are included.

This repository is published as **descriptive institutional research only**. It does not constitute legal, regulatory, or financial advice, and absence of a record within a bounded search scope does not establish non-existence, invalidity, or non-compliance.

## Copyright & usage

All rights reserved. This repository is made publicly available for inspection, academic/research reference, and methodological review. Please contact the repository owner before commercial redistribution or derivative commercial use.
