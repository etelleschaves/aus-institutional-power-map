# Identity and review workflow

**Status:** Adopted and exercised in the Phase 2 APRA pilot  
**Version:** `0.2.0`  
**Decision date:** 12 September 2026

## Identity rules

Canonical entity IDs are immutable and opaque. When a trustworthy external identifier exists, a deterministic UUIDv5-based entity ID is derived from the identifier system and its normalized value. Names are never identifiers.

External identifiers are stored separately with their original and normalized values and optional validity dates. ABNs and ACNs normalize to digits; APRA registration values normalize to uppercase without whitespace. Aliases are normalized only for search and review, and retain their type and validity period.

Person, office and organisation records must never be merged solely because their names resemble one another.

## Automated resolution boundary

An entity candidate is automatically matched only when its trustworthy external identifiers resolve to exactly one canonical entity. Zero matches and conflicting matches enter the review queue. Exact or fuzzy name similarity may rank candidates in a later interface, but it does not authorize an automatic merge.

An event candidate is automatically matched only when its event type, date and an externally identified participant match a canonical event. Other event and assertion proposals remain reviewable.

## Review states

Each source record has one current disposition: `parsed`, `matched`, `unmatched`, `created`, `rejected` or `error`. An unresolved record must have an open queue item and remain visible in the ingest audit.

A reviewer may:

1. **Create** a new canonical entity using the proposed deterministic ID.
2. **Match** the source record to an existing canonical entity and add its reviewed aliases and external identifiers.
3. **Reject** the proposal without deleting its source record or evidence trail.

Every decision records the reviewer, timestamp, rationale and resolution method. Accepted entities and matches are linked to the evidence source and claim-level anchor that motivated the review.

## Batch adjudication

Large authoritative-register identity or relationship queues may be reviewed through a versioned decision manifest. Batch processing does not weaken the single-item rules:

1. the manifest records the exact ingest run, queue item, source record, candidate fingerprint, intended action, target canonical record and rationale;
2. approval requires a named reviewer, timestamp and authorization note;
3. application requires a separate explicit confirmation;
4. the live open queue, candidate fingerprints, target entities and external-identifier conflicts are revalidated immediately before writing;
5. every decision is applied inside one database transaction, so any failure rolls back the entire batch;
6. an immutable receipt records the applied decisions and resulting canonical IDs.

For relationship batches, both endpoint entities must independently resolve through trustworthy external identifiers, and the predicate must permit the resolved subject and object entity types. Relationship IDs are deterministic over the typed endpoints and validity interval.

A draft or ambiguous manifest cannot be applied. A complete-register batch is also rejected if its open queue changes after preparation, ensuring that omitted or concurrently resolved proposals are never silently treated as approved.

## Conflict handling

Multiple canonical matches for source identifiers are a high-priority conflict and must not be resolved automatically. A reviewer should verify the original identifiers, entity type and relevant dates before selecting a record. If evidence remains ambiguous, leave the item open or reject the proposed action; do not collapse the records for convenience.

Mergers, organisational succession and renamed entities are temporal claims. They require explicit evidence and should not be represented by rewriting canonical IDs.

## Completeness invariant

For every completed ingest run:

```text
parsed source records = matched + created + unmatched + rejected + error
```

The exported ingest audit reports both the counts declared when the run completed and the current dispositions after human review. This preserves the initial machine result while showing subsequent resolution work.
