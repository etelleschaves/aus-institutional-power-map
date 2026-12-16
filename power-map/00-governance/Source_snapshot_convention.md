# Source snapshot convention

**Status:** Adopted for the Phase 1 prototype  
**Version:** `0.1.0`  
**Decision date:** 10 September 2026

## Purpose

A source snapshot is the immutable evidence object received by an adapter at a particular retrieval time. It makes extraction reproducible, permits parser regressions to be investigated and prevents a changing web page from silently rewriting the evidentiary record.

The source catalogue describes a source family. An evidence-source record describes one retrieved publication or register extract. A source snapshot records the exact bytes used by a parser. These are separate concepts and receive separate IDs.

## Storage rule

Archived bytes use this content-addressed path:

```text
raw/{catalog_source_id}/{YYYY}/{MM}/{first-two-hash-characters}/{sha256}.{extension}
```

The SHA-256 digest is calculated from the bytes before they are parsed. The snapshot ID is `snap-` plus the first 32 digest characters. Repeated capture of identical bytes is idempotent. A path collision with different bytes is an error.

Every archived snapshot has a canonical JSON manifest under `manifests/{snapshot_id}.json` containing:

- catalogue source ID and canonical URL;
- retrieval timestamp;
- content type, byte length and SHA-256 digest;
- storage path;
- adapter name and version;
- source-specific metadata such as an extract date or declared row count.

Manifests and raw bytes are never edited in place. A correction, new retrieval or rendered version creates another snapshot. Parsed records refer to the snapshot and adapter version that produced them.

## Acquisition modes and rights

Follow the `archive_policy` in the source inventory. Public official registers and pages may be captured for the local research prototype when the recorded policy permits it. Where archiving rights or technical conditions remain uncertain, create a `reference_only` or `pending_rights_review` evidence record rather than storing content.

A JavaScript application shell is not a valid semantic snapshot of the page it fronts. If the source exposes only a shell, acquire the rendered DOM or an official document/API response and label the content type and acquisition method in metadata. The Treasury consultation adapter fails explicitly when given the unrendered application shell.

## Evidence and privacy rules

- Retain only fields required for the project’s declared analytical purpose.
- Do not promote addresses, contact details or other incidental personal information merely because a public register contains them.
- An archived document is evidence, not proof that every extracted claim is verified.
- Claim-level anchors must identify the supporting row, section or other locator.
- Rejected or superseded interpretations remain auditable; the source snapshot is not deleted with them.

## Reproducibility rule

A reproducible ingest is the tuple:

```text
(snapshot SHA-256, adapter name, adapter version, ontology version)
```

The source-record and ingest-run IDs include the snapshot identity, so a changed upstream source produces a new change set rather than overwriting the previous one.
