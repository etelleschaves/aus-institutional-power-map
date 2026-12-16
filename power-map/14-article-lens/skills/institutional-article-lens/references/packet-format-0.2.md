# Article Lens packet 0.2.0

Use for new Lens work. This is a local, noncanonical research contract, not a
canonical import format. Resolve the MAW-AUS root from the selected workspace or
this skill's real path. All paths below are relative to that root.

Read `power-map/14-article-lens/v0.2/schema.json` and the compatible embedded-case
schema `power-map/14-article-lens/schema.json` before authoring. The
[0.1 reference](packet-format.md) documents the embedded case's required fields
and evidence rules; read it in full if constructing a new case. The schemas are
authoritative. Every object rejects unspecified fields except `case`, which is
checked in full by the preserved 0.1 validator.

## Files and commands

Use `power-map/system/.venv/bin/python -B`. From the repository root:

```sh
power-map/system/.venv/bin/python -B power-map/14-article-lens/tools/lens.py lookup "Services Australia"
power-map/system/.venv/bin/python -B power-map/14-article-lens/v0.2/tools/lens_v02.py validate
power-map/system/.venv/bin/python -B power-map/14-article-lens/v0.2/tools/lens_v02.py quantities power-map/14-article-lens/v0.2/packets/grattan-gas-2026-05-31-lens02.json
power-map/system/.venv/bin/python -B power-map/14-article-lens/v0.2/tools/build_reader.py --check
```

Save new envelopes with distinct case IDs under
`power-map/14-article-lens/v0.2/packets/`. Do not alter existing reviewed packets.
Explicit packet paths can be passed to `validate`, including isolated temporary
test packets inside the project. The default reads only the versioned packets.
All checks and lookups are read-only and perform no online research themselves.

After validating, the explicit `build_reader.py --write` command regenerates only
the dedicated `power-map/apps/article-lens/data.js` and `v0.2/reports/*.md`.
It first verifies the frozen preservation manifest and every selected packet.
It does not overwrite original reports. Multi-file output is not transactional;
rerun `--check` after an interrupted build.

`prepare_derivatives.py` is a release-specific migration of the three frozen
examples, NOT a general analysis tool. Do not use it to analyse another source.
Its `--write` refuses to overwrite existing derivatives; `--check` reproduces their
content while ignoring subsequently recorded review metadata.

## Envelope and identity

- `schema_version`: `0.2.0`; `packet_id`: embedded `case.packet_id` plus `-lens02`.
- `created_on`: ISO day, not before the case creation date.
- `case`: a complete compatible 0.1 case, including sources, evidence, entities,
  claims, relationships, report order, gaps, pinned inventory and controls.
  For a new analysis author a new case here; a separate legacy packet file is
  unnecessary. Keep its review `draft` unless that case was actually reviewed.
- `parent`: null for a newly authored case, or `{path, sha256}` identifying a
  reviewed source case. When present, the embedded case must exactly equal the
  parsed parent and the original file bytes must match the pinned hash.
- `controls`: `canonical_record`, `canonical_writes`, `published` and
  `mcp_activated` are all false, matching the embedded case.

Case identities remain packet-local. Never merge across packets by shared labels
or IDs. A pinned inventory no-match is not proof of absence from the wider project.
This release does not expand the identity lookup universe.

## Claim, connection and source annotations

Each case claim must have exactly one `claim_details` entry:

- `claim_id`, `mode`, `jurisdictions`, `conditions`, `qualifiers`,
  `dates`, `assessment_note`.
- `mode` preserves the base kind, except an `announcement` or `analysis` may be
  explicitly typed `proposal`. Modes are proposal, announcement, authority,
  reported_action, documented_action, analysis, identity, jurisdiction,
  negative_finding and unknown. Confidence remains the separate base `status`.
- Authority needs nonempty jurisdictions and conditions. Record the actual
  conditions or explicit assessment limits; placeholders do not establish powers.
- Preserve material qualifiers. All original claim limits stay visible as well.
- Each date has `kind` (publication, announcement, decision, commencement,
  application, exercise or reported_event), `date` using the compatible
  value/precision object, `evidence_refs` and `note`. Known dates require claim
  evidence; partial dates must not become invented exact days. An unknown
  exercise date is allowed to show unverified exercise. A known exercise date
  requires an action claim. Scheduled commencement is not actual performance.

Each connection has one `connection_details` entry with `connection_id`, `mode`
and `note`. Its mode must agree with its supporting claim(s); it must not promote
an announcement, proposal or authority into performance. Mixed modes are allowed
only for an analysis of legacy context/hypothesis links. Old broad `action` edges
do not override these stricter display modes.

Each source has one `source_details` entry:

- `source_id`, `edition`, `content_date`, `inspection_note`, `artifact`.
- `content_date` describes a bounded known content/version date, not an inferred
  historical capture; unknown remains unknown. Explain the date's basis in the
  inspection note. An edition label alone proves no date.
- `artifact` is null or `{path, sha256}` for a local archived file. Inspect the
  file before claiming full-text access. Hashes and paths are literal machine
  fields: never prose-format them. An archive hash does not upgrade access.

Optional `local_evidence` records each contain `id`, `path`, `sha256`, `locator`,
`description`, `claim_ids`, `role` (context or identity) and `limits`. These pin
local context/identity evidence separately from remote citations. Empty claim IDs
are allowed for a bounded project-presence observation. They cannot substitute
for remote substantive support in the compatible case, prove a legal power or
promote an identity match. Local-document-only substantive analysis is a future
contract extension, not a feature to fake with a made-up HTTPS URL.

All file paths are repository-relative, confined to the root and reject symlinks.
Artifact bytes are checked on validation. No external file, website or database is
loaded by these checks.

## Long-document coverage

`coverage` contains `status`, `basis`, `source_id`, `expected_sections` and `rows`.
Use `not_applicable` with empty sections/rows and a reason for a short article
without a bounded recommendation list. Otherwise use `enumerated`.

Each section declares `{id, expected_count}`. Each row has `id`, `section_id`,
`locator`, `claim_id`, `check_claim_ids`, `disposition`, `reason`, `qualifiers`.
`represented` rows require a distinct proposal claim citing the enumerated source.
`deferred` rows require null claim and no check claims, with an explicit reason.
Section counts, uniqueness and references must reconcile.

Mechanism-check claims are not proof of adoption. The 39 Grattan bullets are a
declared chapter-end subset, not all assertions in the report. A reviewer still
has to establish that enumeration and qualifiers faithfully represent the source.

## Quantities and calculations

Each quantity contains `id`, `claim_id`, `evidence_refs`, `subject`, numeric
`value`, `unit`, `period`, `scenario`, `edition`, `note`.
Use `period` for the measurement basis (e.g. annual energy); distinguish endpoint
years in notes when computing a series decline. Do not invent an unresolved
measurement basis to make a comparison validate.

Each calculation contains `id`, `kind`, `input_ids`, nullable
`reported_quantity_id`, `result_unit`, nonnegative `tolerance` and `note`.
Only two operations are currently supported:

- `percent_decrease`: ordered baseline and comparison, positive baseline,
  identical subject/unit/period/scenario/edition, result `%`.
- `unit_conversion`: one input; TJ/PJ and matching `/year` or `/day` rates.
  Total energy and energy rates cannot be interchanged.

Decimal results are derived by code, never manually stored as the new truth.
An optional separate printed comparison gives consistent/discrepancy status.
A discrepancy is a research lead, not authority to alter the source.
Capacity versus output and differing model editions must remain distinct.

## Review and release boundary

`review` has status (`unreviewed` or `assistant_reviewed`), nullable `reviewer`,
`reviewed_on`, `content_sha256`, nonempty `scope` and `limitations`, and
`human_approved: false`. Unreviewed means all three nullable fields are null.

After an actual bounded independent review, obtain the digest:

```sh
power-map/system/.venv/bin/python -B power-map/14-article-lens/v0.2/tools/lens_v02.py review-digest path/to/new-envelope.json
```

Record the reviewer, date, exact digest, actual scope and limits, then validate.
The digest covers canonical JSON of every envelope field except `review`; artifact
and parent hashes are included. A change invalidates the content review. This is
not a cryptographic signature, proof of authorship or protection against someone
deliberately recomputing it. Retain an independent receipt for audit.

Legacy review remains historical context. Assistant review is never human P
approval. Validation tests structure, provenance and selected invariants—not
source truth, legal interpretation, exhaustiveness or causal influence.

Open `power-map/apps/article-lens/index.html` locally to inspect the built reader.
The source-time filter is a conservative publication-date screen, not a verified
archive of everything known at the cutoff. Show the reader's limits when sharing.
Nothing here authorises email, public hosting, MCP deployment or canonical writes.
