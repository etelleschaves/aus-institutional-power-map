# MAW-AUS power-map data system

This directory contains the Phase 1 canonical store and an executable ingestion pipeline.

PostgreSQL is the canonical database. [`migrations/postgresql/0001_initial.sql`](migrations/postgresql/0001_initial.sql) defines the base schema, `0002` adds the MySuper product vocabulary, `0003` adds searchable policy evidence, `0004` adds reform components and claims, `0005` preserves superseded source proposals, and `0006` adds governed non-destructive claim corrections. The SQLite migrations mirror the logical schema for fast deterministic tests. The same application repository, ingest, review and export workflow runs on both backends and produces byte-identical exports.

## Included

- controlled-vocabulary-backed entity, event, relationship and evidence tables;
- content-addressed immutable source snapshots;
- deterministic IDs, aliases and external identifiers;
- exact-identifier matching and a human review queue;
- APRA RSE register XML/ZIP adapter;
- APRA workbook-derived MySuper scope manifest and scoped ingest;
- APRA MySuper product entities and RSE-to-product `OFFERS` relationships;
- duplicate, exact-name alias-candidate and unmatched identity reporting;
- Treasury rendered-consultation-page adapter;
- hash-locked, page-anchored official-policy PDF packages;
- transactional event and reform-linked relationship review batches;
- searchable extracted evidence text;
- APRA 2021 aggregate-result ingestion, a hash-locked contemporaneous identifier register and a deliberately non-canonical result-to-PUI review crosswalk;
- a strict AusTender MAS Panel report adapter, content-addressed source capture, identity-review package and held contract/`PROCURES_FROM` proposals;
- 2021 regulation-making, methodology and consequence events with an explicit Act-versus-regulations attribution boundary;
- deterministic canonical and match/unmatched audit exports;
- commit-or-rollback application transactions;
- isolated-schema PostgreSQL end-to-end testing.

The APRA adapter deliberately omits register addresses. The Treasury source currently serves a JavaScript application shell to a plain HTTP client, so acquisition must supply its rendered DOM; the checked-in fixture represents that semantic shape.

## Set up the application

From the repository root, use Python 3.10 or later. The checked-in local environment was created with Homebrew Python 3.14:

```bash
/opt/homebrew/bin/python3 -m venv power-map/system/.venv
power-map/system/.venv/bin/pip install -e 'power-map/system[postgres,apra,policy,mcp,validation]'
```

The PostgreSQL extra installs Psycopg. The APRA extra installs the read-only workbook parser used to derive the MySuper pilot boundary. The policy extra installs the PDF text extractor used for page-anchored source packages. The MCP extra installs the official Python MCP SDK. The validation extra installs JSON Schema validation for the Phase 0 and `0.3.0` extension fixtures.

## Configure PostgreSQL

The CLI accepts `--database-url`, but the environment is safer for URLs containing credentials:

```bash
export POWER_MAP_DATABASE_URL='postgresql:///maw_aus_power_map'
power-map/system/.venv/bin/power-map init-db
```

Optionally set `POWER_MAP_DATABASE_SCHEMA`, or pass `--schema`, to target an isolated schema. See [`.env.example`](.env.example) for the supported variables. The application does not automatically load `.env` files.

SQLite remains available through `--db PATH`.

## Query the canonical graph

The read-only query contract in `src/power_map/queries.py` is domain-neutral. It operates on canonical entity types, relationships, events, reforms, claims and evidence rather than on superannuation-specific tables. The current superannuation corpus is therefore one populated vertical slice; other institutional domains use the same operations.

Discover stable IDs before requesting detailed records:

```bash
power-map/system/.venv/bin/power-map entity-search \
  --database-url postgresql:///maw_aus_power_map \
  --query Treasury

power-map/system/.venv/bin/power-map reform-list \
  --database-url postgresql:///maw_aus_power_map
```

Inspect a reform, its positions and exact evidence anchors:

```bash
power-map/system/.venv/bin/power-map reform-components \
  --database-url postgresql:///maw_aus_power_map \
  --reform ent-20a594711c355c6fa0f906f7dc8d25d0

power-map/system/.venv/bin/power-map reform-positions \
  --database-url postgresql:///maw_aus_power_map \
  --reform ent-20a594711c355c6fa0f906f7dc8d25d0

power-map/system/.venv/bin/power-map claim-evidence \
  --database-url postgresql:///maw_aus_power_map \
  --claim clm-dcefdf09a87e5ac98b48974c821bbce8
```

The other general query commands are `entity-profile` and `reform-compare`. The APRA historical-outcome application adds `historical-product-outcomes` and `historical-product-profile`; both preserve exact result and identity evidence and treat current presence as a snapshot comparison rather than a lifecycle inference. All operations are bounded and return stable identifiers. A blank result is missing evidence, not evidence of absence. Similar positions are not treated as coordination, causation or influence.

## Generate stable-ID Obsidian views

The Obsidian exporter converts a frozen canonical snapshot into disposable Markdown projections while leaving researcher commentary untouched:

```bash
power-map/system/.venv/bin/power-map obsidian-export \
  --snapshot power-map/05-phase2/reform/canonical-export.2026-09-20/canonical-snapshot.json \
  --output power-map/07-obsidian
```

Every generated record note is named by its immutable canonical ID. Entity, relationship, event, component, claim and evidence-source notes link to one another and retain dates, review state, confidence, exact evidence locators and the source snapshot hash. The generated application views add the complete APRA 2021 result table and the 41-present/39-not-present snapshot comparison. Files under `generated/` are replaceable; the exporter never edits or removes `research-notes/`.

## Build the explorer read model

`explorer-read-model` composes the versioned application payload from the same query functions used by MCP. It does not require an MCP deployment:

```bash
power-map/system/.venv/bin/power-map explorer-read-model \
  --database-url postgresql:///maw_aus_power_map \
  --reform ent-20a594711c355c6fa0f906f7dc8d25d0 \
  --snapshot-date 2026-09-17 \
  --snapshot-sha256 5ba0f0fa7385fdb7542735f94327fc13a74b0ee0344582c27ae1af9b613bfbdc \
  --output /tmp/reform-position-explorer.json
```

The `0.2.0` contract is defined in `06-phase3/contracts/reform-position-explorer.v0.2.0.schema.json`. A checked canonical example is retained beside it. The existing hosted explorer remains on its frozen `0.1.0` snapshot until an authenticated HTTP query service is explicitly approved and deployed.

The historical outcomes application has its own `0.1.0` contract in `06-phase3/contracts/historical-product-outcomes.v0.1.0.schema.json`:

```bash
power-map/system/.venv/bin/power-map historical-outcomes-read-model \
  --database-url postgresql:///maw_aus_power_map \
  --snapshot-date 2026-09-20 \
  --snapshot-sha256 9ca2a6fb3fd73001a86d68efc7e1b6f1214e51a4254e2325071d4bbd8dc6bf3c \
  --output power-map/06-phase3/contracts/examples/historical-product-outcomes.2026-09-20.json
```

Generate the non-canonical research queue for the 39 PUIs not present in the current snapshot with `historical-product-lineage-register`. It creates pending research items only; lifecycle events still require official evidence and human approval.

## Capture the AusTender procurement pilot

The procurement command validates the exact AusTender workbook schema and report criteria, archives the source content-addressably, registers only the evidence snapshot, and writes draft review packages. It does not stage or create canonical procurement records:

```bash
power-map/system/.venv/bin/power-map capture-austender-report \
  --database-url postgresql:///maw_aus_power_map \
  --source /path/to/AusTender-Contract-Notice-by-Standing-Offer.xlsx \
  --data-root power-map/system/data \
  --output power-map/08-procurement-consulting/review
```

The captured `SON3751667` report contains 1,028 unique contract notices, 104 agency source names and 217 supplier ABNs. Agency identities are name-based decisions because the export contains no agency identifier. After row-by-row research and formal review, the approved manifest created 1,023 contract events and 1,019 relationships, matched APRA, and created 319 other organisations. The National Environmental Protection Agency identity and its five dependent event and five relationship proposals remain explicitly unmatched and queued for review.

The governed application utility separates approval, live preflight, exact-hash application and read-only post-ingest verification:

```bash
power-map/system/.venv/bin/python power-map/system/scripts/austender_manifest_application.py verify \
  --database-url postgresql:///maw_aus_power_map
```

The verifier binds the immutable receipt to the approved manifest, checks every action ID and table count, proves complete evidence coverage for resolved canonical records, and confirms that the eleven held records remain unresolved. None of the capture, application or verification commands registers, starts or deploys MCP.

## Build the procurement landscape read model

The procurement analytical layer independently re-parses the archived AusTender workbook, reconciles the full source population and reported notice value to the ingest audit and canonical tables, and then builds a schema-versioned application payload:

```bash
power-map/system/.venv/bin/power-map procurement-reconciliation \
  --database-url postgresql:///maw_aus_power_map \
  --json-output power-map/08-procurement-consulting/review/outputs/procurement-landscape-v0.1.0/austender-analytical-reconciliation.2026-09-26.json \
  --markdown-output power-map/08-procurement-consulting/review/outputs/procurement-landscape-v0.1.0/austender-analytical-reconciliation.2026-09-26.md

power-map/system/.venv/bin/power-map procurement-landscape-read-model \
  --database-url postgresql:///maw_aus_power_map \
  --snapshot-date 2026-09-26 \
  --snapshot-sha256 40f2bcce413317c170dc7d4b8a3d4164aee98b484f9af64716467d82a4fb91a5 \
  --output power-map/06-phase3/contracts/examples/procurement-landscape.2026-09-26.json
```

The contract is defined by `06-phase3/contracts/procurement-landscape.v0.1.0.schema.json`. It includes contract drilldowns, agency and supplier profiles, evidence-linked agency–supplier edges, category summaries, bounded filter values, descriptive concentration metrics and all unresolved source records. Reported value is always labelled as AusTender notice value—not actual expenditure, payment, revenue, profit or value for money.

The read-only `procurement-contracts` query filters by canonical agency or supplier ID, category, contract start date, active-on date and reported notice value. `procurement-contract` retrieves one exact Contract Notice ID and its evidence. These operations are local CLI and application contracts; they do not deploy MCP.

## Audit the reform-position corpus

The corpus QA command writes both machine-readable and human-readable reports. It checks provenance, submission-event and reform links, typed submission relationships, temporal consistency, identity collisions, semantic duplicates, reasons and explicit missingness. It does not replace human stance, component or reason-to-anchor review.

```bash
power-map/system/.venv/bin/power-map corpus-qa \
  --database-url postgresql:///maw_aus_power_map \
  --reform ent-20a594711c355c6fa0f906f7dc8d25d0 \
  --output power-map/04-validation/corpus-qa-2026 \
  --generated-at 2026-09-17 \
  --basename performance-test-position-corpus-qa.2026-09-17
```

The blind independent-coding packet has a separate integrity check that verifies the four local source hashes, the complete 16-cell assignment matrix and absence of canonical answer-key fields:

```bash
power-map/system/.venv/bin/power-map double-coding-packet-validate \
  --manifest power-map/04-validation/double-coding-2026/blind-assignment-manifest.json \
  --template power-map/04-validation/double-coding-2026/coding-template.json \
  --output power-map/04-validation/double-coding-2026/packet-validation.2026-09-17.json
```

## Correct a verified claim without overwriting history

`claim-correction-build` creates a drift-locked manifest from a full replacement-claim JSON document. Drafts do not authorize application. An approved manifest requires a named reviewer and authorization note:

```bash
power-map/system/.venv/bin/power-map claim-correction-build \
  --database-url postgresql:///maw_aus_power_map \
  --claim clm-predecessor-id \
  --replacement replacement-claim.json \
  --reason-code adjudication_correction \
  --rationale "Independent coding found a material semantic difference." \
  --output approved-claim-correction.json \
  --approve \
  --reviewer "reviewer name" \
  --authorization-note "Owner approved the adjudicated correction."
```

Validate against current canonical state, then apply only with explicit confirmation:

```bash
power-map/system/.venv/bin/power-map claim-correction-validate \
  --database-url postgresql:///maw_aus_power_map \
  --manifest approved-claim-correction.json

power-map/system/.venv/bin/power-map claim-correction-apply \
  --database-url postgresql:///maw_aus_power_map \
  --manifest approved-claim-correction.json \
  --receipt claim-correction-receipt.json \
  --confirm-approved
```

Application is atomic. It marks the predecessor `superseded`, inserts a separately identified verified successor, links successor evidence and writes a hash-bearing `claim_corrections` row. The predecessor and its original evidence remain stored. Normal queries return only the verified successor; use `claim-evidence --include-superseded` with a known predecessor ID for an explicit audit trace.

The checked demonstration in `04-validation/correction-demo/` runs against a disposable SQLite fixture and does not modify canonical data.

## Run the read-only MCP server

`power-map-mcp` exposes the same query contract as ten focused tools:

- `search_entities`
- `get_entity_profile`
- `list_reforms`
- `get_reform_components`
- `get_actor_positions`
- `compare_actor_positions`
- `trace_claim_evidence`
- `search_evidence`
- `list_historical_product_outcomes`
- `get_historical_product_outcome`

For a local STDIO client:

```bash
export POWER_MAP_DATABASE_URL='postgresql:///maw_aus_power_map'
power-map/system/.venv/bin/power-map-mcp
```

For local development only, a streamable HTTP endpoint can be bound to loopback at `http://127.0.0.1:8000/mcp`:

```bash
power-map/system/.venv/bin/power-map-mcp --transport streamable-http --port 8000
```

Use [`mcp.config.example.toml`](mcp.config.example.toml) as the project configuration template. Do not commit credential-bearing connection strings. The checked-in example does not change the user's Codex configuration automatically. See the official [Codex MCP configuration](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) and [MCP server design guide](https://developers.openai.com/plugins/build/mcp-server) for supported transports and deployment guidance.

The current interface is appropriate for a local trusted client, but it remains unregistered and unstarted for this project. Do not expose the HTTP transport beyond loopback until authentication, authorization, TLS, rate limiting and audit logging are implemented and deployment is explicitly approved.

## Run the checks

```bash
PYTHONDONTWRITEBYTECODE=1 \
  power-map/system/.venv/bin/python -m unittest discover \
  -s power-map/system/tests -v
python3 power-map/04-validation/validate_phase0.py
```

The regular suite skips PostgreSQL when `POWER_MAP_TEST_DATABASE_URL` is absent. To run the complete cross-backend suite:

```bash
POWER_MAP_TEST_DATABASE_URL='postgresql:///maw_aus_phase1_verify' \
  PYTHONDONTWRITEBYTECODE=1 \
  power-map/system/.venv/bin/python -m unittest discover \
  -s power-map/system/tests -v
```

The integration test creates a randomly named schema and removes that schema after the test.

The local installation currently uses `maw_aus_power_map` as the clean canonical development database and reserves `maw_aus_phase1_verify` for migration and isolated-schema integration tests.

To verify the PostgreSQL migration against a disposable database:

```bash
createdb maw_aus_phase1_verify
psql -v ON_ERROR_STOP=1 -d maw_aus_phase1_verify \
  -f power-map/system/migrations/postgresql/0001_initial.sql
psql -v ON_ERROR_STOP=1 -d maw_aus_phase1_verify \
  -f power-map/system/tests/postgresql_smoke.sql
```

## Build the SQLite demonstrator

```bash
power-map/system/.venv/bin/power-map demo-build \
  --db power-map/system/data/phase1-demo.sqlite \
  --data-root power-map/system/data \
  --output power-map/system/data/exports
```

The command refuses to overwrite an existing database. It loads the Phase 0 fixture, captures and ingests the two source fixtures, accepts one documented APRA entity-creation review, deliberately leaves one APRA record unmatched and writes:

- `canonical-snapshot.json`, a stable, ordered serialization of canonical tables;
- `ingest-audit.json`, including every run’s declared counts, current dispositions, unresolved records and open review items.

For a clean PostgreSQL database or schema, replace `--db` with `--database-url` or set `POWER_MAP_DATABASE_URL`. Run `power-map/system/.venv/bin/power-map --help` for individual ingest, review and export commands.

## Run the APRA MySuper pilot ingest

First capture the official companion workbook and derive the registration-number scope:

```bash
power-map/system/.venv/bin/power-map prepare-apra-scope \
  --database-url postgresql:///maw_aus_power_map \
  --source /path/to/apra-register-workbook.xlsx \
  --output power-map/03-pilots/apra/apra-mysuper-scope.2026-09-07.json \
  --data-root power-map/system/data \
  --extract-date 2026-09-07
```

Then ingest the official RSE XML/ZIP through that scope and write the review report:

```bash
power-map/system/.venv/bin/power-map ingest-apra \
  --database-url postgresql:///maw_aus_power_map \
  --source /path/to/rse-list.zip \
  --scope power-map/03-pilots/apra/apra-mysuper-scope.2026-09-07.json \
  --data-root power-map/system/data

power-map/system/.venv/bin/power-map apra-report \
  --database-url postgresql:///maw_aus_power_map \
  --scope power-map/03-pilots/apra/apra-mysuper-scope.2026-09-07.json \
  --output power-map/05-phase2/apra
```

The scope is defined by presence in APRA’s `MySuper Products` worksheet, not by an XML sector-code proxy. The preparation step reads only the public identifiers and classifications needed to validate that boundary, and the persisted scope excludes contact, address, employer and row-level product details. Scoped ingest creates review proposals; it never creates canonical entities without a recorded review decision.

Create and apply a transactionally guarded identity-decision batch only after reviewing its scope and authorization fields:

```bash
power-map/system/.venv/bin/power-map apra-review-batch-build \
  --database-url postgresql:///maw_aus_power_map \
  --scope power-map/03-pilots/apra/apra-mysuper-scope.2026-09-07.json \
  --output power-map/05-phase2/apra/apra-rse-identity-decisions.2026-09-07.json \
  --approve \
  --reviewer 'reviewer name' \
  --authorization-note 'why this complete batch is approved'

power-map/system/.venv/bin/power-map review-batch-apply \
  --database-url postgresql:///maw_aus_power_map \
  --manifest power-map/05-phase2/apra/apra-rse-identity-decisions.2026-09-07.json \
  --receipt power-map/05-phase2/apra/apra-rse-identity-receipt.2026-09-07.json \
  --confirm-approved
```

The build operation is read-only. Application revalidates every queue item, source candidate fingerprint, target and authoritative identifier before writing, and rolls back the whole batch if any decision fails.

## Add APRA licensee governance

After the scoped RSE entities exist, ingest the licensee organisations and their trustee relationships from the already archived workbook:

```bash
power-map/system/.venv/bin/power-map ingest-apra-governance \
  --database-url postgresql:///maw_aus_power_map \
  --source power-map/system/data/raw/src-apra-super-register/2026/09/f6/f6370e6781be9b8d1e9c31feb77d0aaf31af2f28242f7efa06ae5067609e5740.xlsx \
  --scope power-map/03-pilots/apra/apra-mysuper-scope.2026-09-07.json \
  --data-root power-map/system/data
```

Build and apply the licensee identity batch first. Only then build and apply the relationship batch, because both relationship endpoints must resolve to exactly one canonical entity:

```bash
power-map/system/.venv/bin/power-map apra-licensee-review-batch-build \
  --database-url postgresql:///maw_aus_power_map \
  --scope power-map/03-pilots/apra/apra-mysuper-scope.2026-09-07.json \
  --output power-map/05-phase2/apra/apra-licensee-identity-decisions.2026-09-07.json \
  --approve --reviewer 'reviewer name' --authorization-note 'approval rationale'

power-map/system/.venv/bin/power-map review-batch-apply \
  --database-url postgresql:///maw_aus_power_map \
  --manifest power-map/05-phase2/apra/apra-licensee-identity-decisions.2026-09-07.json \
  --receipt power-map/05-phase2/apra/apra-licensee-identity-receipt.2026-09-07.json \
  --confirm-approved

power-map/system/.venv/bin/power-map apra-relationship-review-batch-build \
  --database-url postgresql:///maw_aus_power_map \
  --scope power-map/03-pilots/apra/apra-mysuper-scope.2026-09-07.json \
  --output power-map/05-phase2/apra/apra-trustee-responsibility-decisions.2026-09-07.json \
  --approve --reviewer 'reviewer name' --authorization-note 'approval rationale'

power-map/system/.venv/bin/power-map review-batch-apply \
  --database-url postgresql:///maw_aus_power_map \
  --manifest power-map/05-phase2/apra/apra-trustee-responsibility-decisions.2026-09-07.json \
  --receipt power-map/05-phase2/apra/apra-trustee-responsibility-receipt.2026-09-07.json \
  --confirm-approved
```

Finish with `apra-governance-report` to verify coverage, endpoint types, evidence links and unresolved items.

The governance edge is `RESPONSIBLE_FOR` with role `RSE trustee/licensee`. The workbook establishes formal trusteeship and licence responsibility, but does not establish who performs day-to-day operational administration; therefore this ingest does not assert `ADMINISTERS`.

## Add APRA MySuper products

The product model is documented in `00-governance/MySuper_product_model.md`. Products use top-level type `product`, subtype `mysuper_product` and the APRA Product Unique Identifier. The workbook extract date is retained as an `as_of` qualifier rather than treated as an authorisation start date.

Ingest the product candidates and RSE-to-product relationship proposals from the archived workbook:

```bash
power-map/system/.venv/bin/power-map ingest-apra-mysuper-products \
  --database-url postgresql:///maw_aus_power_map \
  --source power-map/system/data/raw/src-apra-super-register/2026/09/f6/f6370e6781be9b8d1e9c31feb77d0aaf31af2f28242f7efa06ae5067609e5740.xlsx \
  --scope power-map/03-pilots/apra/apra-mysuper-scope.2026-09-07.json \
  --data-root power-map/system/data
```

Review and apply product identities before the `OFFERS` relationships so every endpoint resolves uniquely:

```bash
power-map/system/.venv/bin/power-map apra-product-review-batch-build \
  --database-url postgresql:///maw_aus_power_map \
  --scope power-map/03-pilots/apra/apra-mysuper-scope.2026-09-07.json \
  --output power-map/05-phase2/apra/apra-mysuper-product-identity-decisions.2026-09-07.json \
  --approve --reviewer 'reviewer name' --authorization-note 'approval rationale'

power-map/system/.venv/bin/power-map review-batch-apply \
  --database-url postgresql:///maw_aus_power_map \
  --manifest power-map/05-phase2/apra/apra-mysuper-product-identity-decisions.2026-09-07.json \
  --receipt power-map/05-phase2/apra/apra-mysuper-product-identity-receipt.2026-09-07.json \
  --confirm-approved

power-map/system/.venv/bin/power-map apra-product-offer-review-batch-build \
  --database-url postgresql:///maw_aus_power_map \
  --scope power-map/03-pilots/apra/apra-mysuper-scope.2026-09-07.json \
  --output power-map/05-phase2/apra/apra-mysuper-product-offer-decisions.2026-09-07.json \
  --approve --reviewer 'reviewer name' --authorization-note 'approval rationale'

power-map/system/.venv/bin/power-map review-batch-apply \
  --database-url postgresql:///maw_aus_power_map \
  --manifest power-map/05-phase2/apra/apra-mysuper-product-offer-decisions.2026-09-07.json \
  --receipt power-map/05-phase2/apra/apra-mysuper-product-offer-receipt.2026-09-07.json \
  --confirm-approved
```

Finish with `apra-mysuper-report`. It checks product and RSE coverage, identifier uniqueness, endpoint types, evidence links, review closure and exclusion of employer fields.

## Add an official policy-document package

Each file in `05-phase2/reform/source-packages/*.package.json` declares the official URL, expected SHA-256, source scope, proposed records, PDF page locators and terms that must be present on those pages. A proposal may use the legacy singular `source_anchor` or a non-empty `source_anchors` array when its statement or reasons span pages. Ingestion fails closed when the source hash or any required anchor text changes, and review application links every retained anchor to the canonical record:

```bash
power-map/system/.venv/bin/power-map ingest-policy-document \
  --database-url postgresql:///maw_aus_power_map \
  --source /path/to/official-document.pdf \
  --package power-map/05-phase2/reform/source-packages/example.package.json \
  --data-root power-map/system/data
```

For a component-position source, first load the approved component taxonomy:

```bash
power-map/system/.venv/bin/power-map reform-components-load \
  --database-url postgresql:///maw_aus_power_map \
  --manifest power-map/05-phase2/reform/performance-test-components-2026.json
```

Use `source-review-batch-build` separately for `entity`, `event`, `relationship` and `claim` proposals, applying dependencies in that order. Event application resolves participants and reform references through authoritative external identifiers. Relationship application rechecks endpoint types, reform identity and deterministic relationship IDs inside one transaction. Claim application additionally rechecks the claimant, reform component and submission-event links before writing the evidence-backed position.

The scalable submission path is therefore: catalog the primary institutional source; download and hash the PDF; define page-anchored proposals in a package; ingest; apply the four review batches in dependency order; then export and audit. Missing source discussion creates no claim, while conditional language is retained as `conditional` rather than flattened to binary support or opposition.

Content snapshots remain immutable when the same bytes are reprocessed by a newer adapter version. The new adapter version creates a distinct ingest run and source-record set while reusing the original snapshot. Once the corrected proposals have been checked, supersede the replaced open queue items as one transaction so both the queue items and their source records carry the superseded disposition while their audit history is retained:

```bash
power-map/system/.venv/bin/power-map review-supersede \
  --database-url postgresql:///maw_aus_power_map \
  --items rev-first rev-second \
  --reviewer 'reviewer name' \
  --notes 'Replaced by corrected proposals from policy_document 0.3.0.'
```

Preflight a multi-source batch index before database work:

```bash
power-map/system/.venv/bin/power-map submission-batch-validate \
  --manifest power-map/05-phase2/reform/submission-position-pilot.v0.1.0.json
```

Track discovery and review staging separately from canonical ingestion with a coverage register. Validation cross-checks every `ingested` entry and every `located` + `review_proposals` staging entry against its linked batch package, including the package ID, canonical document URL and SHA-256. Other statuses remain discovery facts and cannot create canonical claims:

```bash
power-map/system/.venv/bin/power-map submission-coverage-validate \
  --register power-map/05-phase2/reform/submission-coverage-register.2026-09-17.json

power-map/system/.venv/bin/power-map submission-import-queue \
  --register power-map/05-phase2/reform/submission-coverage-register.2026-09-17.json \
  --output power-map/05-phase2/reform/submission-import-queue.2026-09-17.json
```

The import queue is deterministic and non-approving. It distinguishes documents ready to acquire, inaccessible documents requiring access resolution, staged packages awaiting proposal review, confirmed submissions without a located public copy and selected sources to recheck. It never assigns a stance or bypasses the entity → event → relationship → claim review order.

Search the archived page/table text with:

```bash
power-map/system/.venv/bin/power-map evidence-search \
  --database-url postgresql:///maw_aus_power_map \
  --query 'risk-adjusted returns'
```

The 2021 results workbook has no durable product identifiers. The older `apra-2021-product-crosswalk` therefore compares names against the current register and writes review candidates only.

The stronger continuity workflow first captures APRA's immediately preceding 30 August 2021 identifier register, then resolves the result rows to contemporaneous Product Unique Identifier candidates and checks whether those identifiers appear in the current register:

```bash
power-map/system/.venv/bin/power-map capture-apra-mysuper-register-2021 \
  --database-url postgresql:///maw_aus_power_map \
  --source /path/to/apra-mysuper-register-30-august-2021.xlsx \
  --data-root power-map/system/data \
  --retrieved-at 2026-09-17T18:30:00Z

power-map/system/.venv/bin/power-map apra-2021-identifier-continuity \
  --historical-results /path/to/apra-performance-results-31-august-2021.xlsx \
  --historical-register /path/to/apra-mysuper-register-30-august-2021.xlsx \
  --current-register /path/to/current-apra-superannuation-register.xlsx \
  --output power-map/05-phase2/reform \
  --generated-at 2026-09-17T18:30:00Z
```

The initial report keeps all mappings non-canonical: 74 are unique exact fund-and-product-name candidates and six are unique same-fund, same-product-type candidates with differing labels. All 80 require human review because names are not authoritative identifiers. `canonical_links_created` remains `0`, and absence from the current register is not interpreted as a closure, merger, transfer or successor event.

After explicit approval, create a drift-locked identity manifest, stage the tested products from the historical register, apply only the historical products not already identified by PUI, then stage and apply the product-level result events:

```bash
power-map/system/.venv/bin/power-map apra-2021-identity-decisions \
  --continuity-report power-map/05-phase2/reform/apra-2021-identifier-continuity.json \
  --output power-map/05-phase2/reform/apra-2021-result-product-identity-decisions.json \
  --approve --reviewer 'reviewer name' \
  --authorization-note 'Approval rationale'

power-map/system/.venv/bin/power-map ingest-apra-tested-products-2021 \
  --database-url postgresql:///maw_aus_power_map \
  --source /path/to/apra-mysuper-register-30-august-2021.xlsx \
  --decisions power-map/05-phase2/reform/apra-2021-result-product-identity-decisions.json \
  --data-root power-map/system/data

power-map/system/.venv/bin/power-map ingest-apra-product-results-2021 \
  --database-url postgresql:///maw_aus_power_map \
  --source /path/to/apra-performance-results-31-august-2021.xlsx \
  --decisions power-map/05-phase2/reform/apra-2021-result-product-identity-decisions.json \
  --data-root power-map/system/data
```

Use `source-review-batch-build` and `review-batch-apply --confirm-approved` for the product-entity batch before the event batch. On the canonical corpus, 41 PUIs match existing products, 39 create historical products and all 80 result events create successfully. Each event retains its workbook row, original result indicator, mapping method and confidence. Historical status does not assert a closure date or successor.

### 2021 regulations and consequence layer

The two `yfys-underperformance-regulations-*.package.json` packages archive and ingest the as-made instrument and registered explanatory statement. The canonical layer records four events: making, whole-instrument commencement, methodology commencement and consequence-rule commencement. The consequence event retains the prescribed notice information and APRA reopening condition as structured attributes.

The model does not claim that the regulations created the two-consecutive-failure prohibition. That obligation is attributed to subsection 60F(2) of the Superannuation Industry (Supervision) Act 1993, as inserted by the 2021 Act. The regulations are attributed only the notice form and information requirements and the condition under which APRA may make a reopening determination. The explanatory statement supplies additional linked evidence for member notice, website disclosure, reopening and combined-product anti-avoidance functions.

Apply the regulations event batch before the explanatory-statement relationship batch because APRA's `IMPLEMENTS` relationship cites the instrument-commencement event as its verified basis. See `05-phase2/reform/regulations-consequence-report.2026-09-14.md` for the applied-state audit.

## Operational boundary

The checked-in source fixtures are parser tests, not a claim of complete source coverage. Live acquisition should record retrieval time and source metadata, follow the archive policy in the source inventory and preserve every unresolved source record for review.
