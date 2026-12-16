BEGIN;

CREATE TABLE IF NOT EXISTS schema_migrations (
    version TEXT PRIMARY KEY,
    applied_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE entity_type_vocabulary (
    entity_type TEXT PRIMARY KEY,
    definition TEXT NOT NULL
);

CREATE TABLE predicate_vocabulary (
    predicate TEXT PRIMARY KEY,
    definition TEXT NOT NULL,
    subject_types JSONB NOT NULL,
    object_types JSONB NOT NULL
);

CREATE TABLE resistance_channel_vocabulary (
    channel TEXT PRIMARY KEY
);

CREATE TABLE decision_stage_vocabulary (
    stage TEXT PRIMARY KEY,
    ordinal SMALLINT NOT NULL UNIQUE
);

CREATE TABLE source_catalog (
    catalog_source_id TEXT PRIMARY KEY CHECK (catalog_source_id ~ '^src-[a-z0-9][a-z0-9-]*$'),
    name TEXT NOT NULL,
    source_family TEXT NOT NULL,
    publisher TEXT NOT NULL,
    canonical_url TEXT NOT NULL,
    jurisdictions JSONB NOT NULL,
    coverage_scope TEXT NOT NULL,
    evidence_tier SMALLINT NOT NULL CHECK (evidence_tier BETWEEN 1 AND 3),
    access_method TEXT NOT NULL,
    update_expectation TEXT NOT NULL,
    archive_policy TEXT NOT NULL,
    priority TEXT NOT NULL CHECK (priority IN ('mvp', 'next', 'later')),
    external_identifiers JSONB NOT NULL,
    defines_coverage_universe BOOLEAN NOT NULL,
    inventory_version TEXT NOT NULL,
    loaded_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE evidence_sources (
    evidence_source_id TEXT PRIMARY KEY CHECK (evidence_source_id ~ '^src-[a-z0-9][a-z0-9-]*$'),
    catalog_source_id TEXT REFERENCES source_catalog(catalog_source_id),
    source_type TEXT NOT NULL,
    authority_tier SMALLINT NOT NULL CHECK (authority_tier BETWEEN 1 AND 3),
    publisher TEXT NOT NULL,
    title TEXT NOT NULL,
    canonical_url TEXT NOT NULL,
    published_at DATE,
    retrieved_at TIMESTAMPTZ NOT NULL,
    snapshot_status TEXT NOT NULL CHECK (snapshot_status IN ('archived', 'reference_only', 'pending_rights_review', 'unavailable')),
    content_hash TEXT,
    archived_location TEXT,
    jurisdictions JSONB NOT NULL,
    review_status TEXT NOT NULL CHECK (review_status IN ('proposed', 'verified', 'disputed', 'rejected', 'superseded')),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    notes TEXT
);

CREATE TABLE source_snapshots (
    snapshot_id TEXT PRIMARY KEY CHECK (snapshot_id ~ '^snap-[a-f0-9]{32}$'),
    evidence_source_id TEXT NOT NULL UNIQUE REFERENCES evidence_sources(evidence_source_id),
    catalog_source_id TEXT NOT NULL REFERENCES source_catalog(catalog_source_id),
    canonical_url TEXT NOT NULL,
    retrieved_at TIMESTAMPTZ NOT NULL,
    content_type TEXT NOT NULL,
    sha256 TEXT NOT NULL CHECK (sha256 ~ '^[a-f0-9]{64}$'),
    byte_length BIGINT NOT NULL CHECK (byte_length >= 0),
    storage_path TEXT NOT NULL,
    adapter_name TEXT NOT NULL,
    adapter_version TEXT NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    UNIQUE (catalog_source_id, sha256)
);

CREATE TABLE evidence_anchors (
    anchor_id TEXT PRIMARY KEY CHECK (anchor_id ~ '^anc-[a-z0-9][a-z0-9-]*$'),
    evidence_source_id TEXT NOT NULL REFERENCES evidence_sources(evidence_source_id) ON DELETE CASCADE,
    anchor_type TEXT NOT NULL CHECK (anchor_type IN ('page', 'line', 'section', 'paragraph', 'table', 'row', 'register_entry', 'url_fragment', 'whole_document')),
    locator TEXT NOT NULL,
    paraphrase TEXT NOT NULL,
    verbatim_quote TEXT,
    created_at TIMESTAMPTZ NOT NULL,
    UNIQUE (evidence_source_id, anchor_type, locator)
);

CREATE TABLE entities (
    entity_id TEXT PRIMARY KEY CHECK (entity_id ~ '^ent-[a-z0-9][a-z0-9-]*$'),
    entity_type TEXT NOT NULL REFERENCES entity_type_vocabulary(entity_type),
    entity_subtypes JSONB NOT NULL DEFAULT '[]'::jsonb,
    canonical_name TEXT NOT NULL,
    description TEXT,
    jurisdictions JSONB NOT NULL,
    tags JSONB NOT NULL DEFAULT '[]'::jsonb,
    status TEXT NOT NULL CHECK (status IN ('current', 'former', 'defunct', 'proposed', 'historical', 'unknown')),
    valid_from DATE,
    valid_to DATE,
    review_status TEXT NOT NULL CHECK (review_status IN ('proposed', 'verified', 'disputed', 'rejected', 'superseded')),
    confidence TEXT NOT NULL CHECK (confidence IN ('high', 'medium', 'low')),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    notes TEXT,
    CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from)
);

CREATE INDEX entities_name_idx ON entities (lower(canonical_name));
CREATE INDEX entities_type_idx ON entities (entity_type);

CREATE TABLE entity_aliases (
    alias_id TEXT PRIMARY KEY CHECK (alias_id ~ '^als-[a-f0-9]{32}$'),
    entity_id TEXT NOT NULL REFERENCES entities(entity_id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    normalized_name TEXT NOT NULL,
    alias_type TEXT NOT NULL CHECK (alias_type IN ('abbreviation', 'former_name', 'trading_name', 'common_name', 'alternate_spelling')),
    valid_from DATE,
    valid_to DATE,
    created_at TIMESTAMPTZ NOT NULL,
    CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from),
    UNIQUE (entity_id, normalized_name, alias_type, valid_from)
);

CREATE INDEX entity_aliases_normalized_idx ON entity_aliases (normalized_name);

CREATE TABLE external_identifiers (
    external_identifier_id TEXT PRIMARY KEY CHECK (external_identifier_id ~ '^xid-[a-f0-9]{32}$'),
    entity_id TEXT NOT NULL REFERENCES entities(entity_id) ON DELETE CASCADE,
    system TEXT NOT NULL,
    value TEXT NOT NULL,
    normalized_value TEXT NOT NULL,
    valid_from DATE,
    valid_to DATE,
    created_at TIMESTAMPTZ NOT NULL,
    CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from),
    UNIQUE (system, normalized_value, entity_id)
);

CREATE INDEX external_identifiers_lookup_idx ON external_identifiers (system, normalized_value);

CREATE TABLE events (
    event_id TEXT PRIMARY KEY CHECK (event_id ~ '^evt-[a-z0-9][a-z0-9-]*$'),
    event_type TEXT NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    event_date DATE,
    event_end_date DATE,
    date_precision TEXT NOT NULL CHECK (date_precision IN ('day', 'month', 'year', 'range', 'unknown')),
    decision_stage TEXT REFERENCES decision_stage_vocabulary(stage),
    jurisdictions JSONB NOT NULL,
    outcome_status TEXT NOT NULL CHECK (outcome_status IN ('announced', 'proposed', 'consulting', 'introduced', 'enacted', 'commenced', 'implemented', 'completed', 'withdrawn', 'unknown')),
    review_status TEXT NOT NULL CHECK (review_status IN ('proposed', 'verified', 'disputed', 'rejected', 'superseded')),
    confidence TEXT NOT NULL CHECK (confidence IN ('high', 'medium', 'low')),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    notes TEXT,
    CHECK (event_end_date IS NULL OR event_date IS NULL OR event_end_date >= event_date)
);

CREATE INDEX events_date_idx ON events (event_date);

CREATE TABLE event_participants (
    event_id TEXT NOT NULL REFERENCES events(event_id) ON DELETE CASCADE,
    entity_id TEXT NOT NULL REFERENCES entities(entity_id),
    role TEXT NOT NULL,
    PRIMARY KEY (event_id, entity_id, role)
);

CREATE TABLE event_reforms (
    event_id TEXT NOT NULL REFERENCES events(event_id) ON DELETE CASCADE,
    reform_id TEXT NOT NULL REFERENCES entities(entity_id),
    PRIMARY KEY (event_id, reform_id)
);

CREATE TABLE relationships (
    relationship_id TEXT PRIMARY KEY CHECK (relationship_id ~ '^rel-[a-z0-9][a-z0-9-]*$'),
    subject_id TEXT NOT NULL REFERENCES entities(entity_id),
    predicate TEXT NOT NULL REFERENCES predicate_vocabulary(predicate),
    object_id TEXT NOT NULL REFERENCES entities(entity_id),
    valid_from DATE,
    valid_to DATE,
    recorded_at TIMESTAMPTZ NOT NULL,
    superseded_at TIMESTAMPTZ,
    jurisdictions JSONB NOT NULL,
    reform_id TEXT REFERENCES entities(entity_id),
    assertion_type TEXT NOT NULL CHECK (assertion_type IN ('observed', 'declared', 'derived', 'hypothesis')),
    review_status TEXT NOT NULL CHECK (review_status IN ('proposed', 'verified', 'disputed', 'rejected', 'superseded')),
    confidence TEXT NOT NULL CHECK (confidence IN ('high', 'medium', 'low')),
    resistance_channels JSONB NOT NULL DEFAULT '[]'::jsonb,
    decision_stages JSONB NOT NULL DEFAULT '[]'::jsonb,
    qualifiers JSONB NOT NULL DEFAULT '{}'::jsonb,
    derivation_rule TEXT,
    input_record_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    hypothesis_text TEXT,
    falsification_condition TEXT,
    alternative_explanations JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    notes TEXT,
    CHECK (subject_id <> object_id),
    CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from),
    CHECK (superseded_at IS NULL OR superseded_at >= recorded_at),
    CHECK (assertion_type <> 'hypothesis' OR (hypothesis_text IS NOT NULL AND falsification_condition IS NOT NULL))
);

CREATE INDEX relationships_subject_idx ON relationships (subject_id, predicate);
CREATE INDEX relationships_object_idx ON relationships (object_id, predicate);
CREATE INDEX relationships_reform_idx ON relationships (reform_id);

CREATE TABLE relationship_events (
    relationship_id TEXT NOT NULL REFERENCES relationships(relationship_id) ON DELETE CASCADE,
    event_id TEXT NOT NULL REFERENCES events(event_id),
    PRIMARY KEY (relationship_id, event_id)
);

CREATE TABLE record_evidence (
    record_kind TEXT NOT NULL CHECK (record_kind IN ('entity', 'event', 'relationship')),
    record_id TEXT NOT NULL,
    evidence_source_id TEXT NOT NULL,
    anchor_id TEXT,
    PRIMARY KEY (record_kind, record_id, evidence_source_id, anchor_id)
);

CREATE TABLE ingest_runs (
    ingest_run_id TEXT PRIMARY KEY CHECK (ingest_run_id ~ '^run-[a-f0-9]{32}$'),
    adapter_name TEXT NOT NULL,
    adapter_version TEXT NOT NULL,
    snapshot_id TEXT NOT NULL REFERENCES source_snapshots(snapshot_id),
    started_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ,
    status TEXT NOT NULL CHECK (status IN ('running', 'completed', 'failed')),
    counts JSONB NOT NULL DEFAULT '{}'::jsonb,
    error TEXT,
    UNIQUE (adapter_name, adapter_version, snapshot_id)
);

CREATE TABLE source_records (
    source_record_id TEXT PRIMARY KEY CHECK (source_record_id ~ '^srec-[a-f0-9]{32}$'),
    ingest_run_id TEXT NOT NULL REFERENCES ingest_runs(ingest_run_id) ON DELETE CASCADE,
    source_external_key TEXT NOT NULL,
    proposed_record_type TEXT NOT NULL CHECK (proposed_record_type IN ('entity', 'event', 'relationship')),
    payload JSONB NOT NULL,
    resolution_status TEXT NOT NULL CHECK (resolution_status IN ('parsed', 'matched', 'unmatched', 'created', 'rejected', 'error')),
    canonical_record_id TEXT,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    UNIQUE (ingest_run_id, source_external_key, proposed_record_type)
);

CREATE TABLE identity_resolutions (
    resolution_id TEXT PRIMARY KEY CHECK (resolution_id ~ '^ires-[a-f0-9]{32}$'),
    source_record_id TEXT NOT NULL REFERENCES source_records(source_record_id) ON DELETE CASCADE,
    method TEXT NOT NULL CHECK (method IN ('exact_external_id', 'human_create', 'human_match', 'rejected')),
    canonical_entity_id TEXT REFERENCES entities(entity_id),
    confidence TEXT NOT NULL CHECK (confidence IN ('high', 'medium', 'low')),
    reviewer TEXT,
    resolved_at TIMESTAMPTZ NOT NULL,
    rationale TEXT NOT NULL,
    UNIQUE (source_record_id, method, canonical_entity_id)
);

CREATE TABLE review_queue (
    queue_item_id TEXT PRIMARY KEY CHECK (queue_item_id ~ '^rev-[a-f0-9]{32}$'),
    queue_type TEXT NOT NULL CHECK (queue_type IN ('identity', 'assertion', 'source_change', 'conflict')),
    source_record_id TEXT REFERENCES source_records(source_record_id) ON DELETE CASCADE,
    proposed_action TEXT NOT NULL,
    reason_code TEXT NOT NULL,
    priority TEXT NOT NULL CHECK (priority IN ('low', 'normal', 'high')),
    payload JSONB NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('open', 'accepted', 'rejected', 'superseded')),
    created_at TIMESTAMPTZ NOT NULL,
    resolved_at TIMESTAMPTZ,
    resolved_by TEXT,
    resolution_notes TEXT
);

CREATE INDEX review_queue_open_idx ON review_queue (status, priority, queue_type);

CREATE TABLE export_runs (
    export_run_id TEXT PRIMARY KEY CHECK (export_run_id ~ '^exp-[a-f0-9]{32}$'),
    snapshot_date DATE NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    sha256 TEXT NOT NULL CHECK (sha256 ~ '^[a-f0-9]{64}$'),
    storage_path TEXT NOT NULL,
    record_counts JSONB NOT NULL
);

INSERT INTO schema_migrations(version)
VALUES ('0001_initial')
ON CONFLICT (version) DO NOTHING;

COMMIT;
