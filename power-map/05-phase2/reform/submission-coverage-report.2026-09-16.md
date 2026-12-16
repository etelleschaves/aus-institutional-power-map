# 2026 performance-test submission coverage — 16 September 2026

## Outcome

The project now has a validated, machine-readable coverage boundary for public institutional submissions to Treasury consultation `c2026-763205`. The first register contains 18 entries:

| Status | Count | Meaning |
| --- | ---: | --- |
| `ingested` | 5 | Public document is hash-locked, packaged, human-reviewed and canonical. |
| `located` | 9 | Public document is acquired and hash-locked, and its semantic proposals are staged for human review. |
| `inaccessible` | 0 | The two earlier access exceptions were resolved through user-supplied browser downloads. |
| `confirmed_no_public_copy` | 1 | The institution confirms it submitted, but a public submission document was not located. |
| `not_located` | 3 | A selected high-salience institutional source was checked without locating a public 2026 submission. |
| `duplicate`, `excluded` | 0 | No entry currently has these statuses. |

This is a discovery-led public-source register, not a census of submissions Treasury received. The Treasury consultation page did not expose a complete published submission list at the snapshot date. Absence, `not_located` status or lack of a public copy does not establish that an actor did not submit, was not consulted or did not exert influence.

## Coverage entries

### Already ingested

- Super Members Council of Australia
- Actuaries Institute
- Climate Capital Forum
- National Seniors Australia
- CPA Australia and Chartered Accountants Australia and New Zealand, represented once as a joint arrangement

### Acquired and staged for review

- Association of Superannuation Funds of Australia
- AustralianSuper
- Australian Sustainable Finance Institute
- The Conexus Institute
- Responsible Investment Association Australasia
- Rest Super
- CFA Society Australia
- Clean Energy Investor Group
- Australian Investment Council

The nine PDFs are now hash-locked, represented by the linked expansion and access-completion manifests, and loaded into PostgreSQL as 59 unresolved review proposals: eight entities, nine submission events, nine submission relationships and 33 claims. Their coverage status remains `located`, rather than `ingested`, until the four-stage human review path makes the proposals canonical.

### Resolved access exceptions

- Association of Superannuation Funds of Australia — the official 14-page PDF was downloaded manually, verified and hash-locked.
- AustralianSuper — the official 8-page PDF was downloaded manually, verified and hash-locked.

Both were staged in a separate access-completion batch so that the original seven-source expansion manifest remains auditable. AustralianSuper reuses its existing APRA-backed canonical RSE identity rather than proposing a duplicate entity.

### Submission confirmed; public copy not located

- Financial Services Council — its September 2026 policy update confirms that it made a submission. The checked resource pages did not expose the submission document. Its 8 May media release is public position evidence but is not treated as the submission.

### Selected negative searches

- HESTA — the current public policy-submission index lists other 2026 submissions but no public item with this consultation title.
- Cbus Super — the current submissions index lists other 2026 items and a 2024 performance-test submission, but no public 2026 consultation submission.
- Super Consumers Australia — targeted searches found a contemporaneous public position and the organisation's 2024 submission, but no public 2026 consultation submission.

These three checks are leads for later rechecking, not a complete stakeholder universe and not evidence that the organisations did not submit privately or through representative bodies.

## Discovery method

The snapshot used:

1. the Treasury consultation page to define the reform and consultation window;
2. exact-title web discovery;
3. targeted searches of official institutional domains;
4. current institutional policy/submission indexes; and
5. links from primary institutional pages.

Only institutional pages and their own document hosts are retained as coverage evidence. Search-result pages are discovery aids and are not stored as canonical sources.

## Governed import path

The register is validated against the canonical five-source pilot batch, the staged seven-source expansion batch and the staged two-source access-completion batch. Every pilot package must appear exactly once as an `ingested` entry. Every staged package must appear exactly once as a `located` plus `review_proposals` entry. Package ID, canonical document URL and SHA-256 must match in either state.

For newly located sources the governed path stops before unreviewed semantics become canonical:

1. acquire the institutional document;
2. compute and pin its SHA-256;
3. add a Tier 2 source-catalog entry;
4. draft page-anchored entity, event, relationship and claim proposals;
5. ingest with the policy-document adapter;
6. apply human-approved review batches in dependency order; and
7. change the coverage status to `ingested` only after the canonical review path succeeds.

Steps 1–5 are complete for all nine staged sources. Eight draft identity-decision manifests are available, and an AustralianSuper event decision is already buildable because its APRA-backed entity is canonical. None is approved. The queue never creates canonical claims or approves stance, component assignment or reasons.

## Artifacts and commands

- Register: `submission-coverage-register.2026-09-16.json`
- JSON Schema: `01-ontology/schemas/submission_coverage_register.schema.v0.1.0.json`
- Derived queue: `submission-import-queue.2026-09-16.json`
- Access-completion report: `submission-position-access-completion-report.2026-09-16.md`

Validate the register:

```bash
power-map/system/.venv/bin/power-map submission-coverage-validate \
  --register power-map/05-phase2/reform/submission-coverage-register.2026-09-16.json
```

Regenerate the deterministic, non-approving queue:

```bash
power-map/system/.venv/bin/power-map submission-import-queue \
  --register power-map/05-phase2/reform/submission-coverage-register.2026-09-16.json \
  --output power-map/05-phase2/reform/submission-import-queue.2026-09-16.json
```

The seven-source batch manifest is `submission-position-expansion.v0.1.0.json`; the two-source completion manifest is `submission-position-access-completion.v0.1.0.json`. Their staging reports are adjacent. The current queue SHA-256 is `049f937f90b7d489e01c176f11d48bb72251076026700b417df8029a21eb1c4f`.

## Next gate

Review the eight draft entity decisions and the draft AustralianSuper event decision. After approved prerequisites are applied, build and review the remaining event, relationship and claim decisions in dependency order. Discovery breadth must still be reassessed before making any corpus-level claim about stakeholder representation.
