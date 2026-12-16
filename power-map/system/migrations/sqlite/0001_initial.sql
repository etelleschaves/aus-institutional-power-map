PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_migrations (
    version TEXT PRIMARY KEY,
    applied_at TEXT NOT NULL
);

CREATE TABLE entity_type_vocabulary (
    entity_type TEXT PRIMARY KEY,
    definition TEXT NOT NULL
);

CREATE TABLE predicate_vocabulary (
    predicate TEXT PRIMARY KEY,
    definition TEXT NOT NULL,
    subject_types TEXT NOT NULL,
    object_types TEXT NOT NULL
);

CREATE TABLE resistance_channel_vocabulary (
    channel TEXT PRIMARY KEY
);

CREATE TABLE decision_stage_vocabulary (
    stage TEXT PRIMARY KEY,
    ordinal INTEGER NOT NULL UNIQUE
);

CREATE TABLE source_catalog (
    catalog_source_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    source_family TEXT NOT NULL,
    publisher TEXT NOT NULL,
    canonical_url TEXT NOT NULL,
    jurisdictions TEXT NOT NULL,
    coverage_scope TEXT NOT NULL,
    evidence_tier INTEGER NOT NULL CHECK (evidence_tier BETWEEN 1 AND 3),
    access_method TEXT NOT NULL,
    update_expectation TEXT NOT NULL,
    archive_policy TEXT NOT NULL,
    priority TEXT NOT NULL CHECK (priority IN ('mvp', 'next', 'later')),
    external_identifiers TEXT NOT NULL,
    defines_coverage_universe INTEGER NOT NULL CHECK (defines_coverage_universe IN (0, 1)),
    inventory_version TEXT NOT NULL,
    loaded_at TEXT NOT NULL
);

CREATE TABLE evidence_sources (
    evidence_source_id TEXT PRIMARY KEY,
    catalog_source_id TEXT REFERENCES source_catalog(catalog_source_id),
    source_type TEXT NOT NULL,
    authority_tier INTEGER NOT NULL CHECK (authority_tier BETWEEN 1 AND 3),
    publisher TEXT NOT NULL,
    title TEXT NOT NULL,
    canonical_url TEXT NOT NULL,
    published_at TEXT,
    retrieved_at TEXT NOT NULL,
    snapshot_status TEXT NOT NULL,
    content_hash TEXT,
    archived_location TEXT,
    jurisdictions TEXT NOT NULL,
    review_status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    notes TEXT
);

CREATE TABLE source_snapshots (
    snapshot_id TEXT PRIMARY KEY,
    evidence_source_id TEXT NOT NULL UNIQUE REFERENCES evidence_sources(evidence_source_id),
    catalog_source_id TEXT NOT NULL REFERENCES source_catalog(catalog_source_id),
    canonical_url TEXT NOT NULL,
    retrieved_at TEXT NOT NULL,
    content_type TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    byte_length INTEGER NOT NULL CHECK (byte_length >= 0),
    storage_path TEXT NOT NULL,
    adapter_name TEXT NOT NULL,
    adapter_version TEXT NOT NULL,
    metadata TEXT NOT NULL DEFAULT '{}',
    UNIQUE (catalog_source_id, sha256)
);

CREATE TABLE evidence_anchors (
    anchor_id TEXT PRIMARY KEY,
    evidence_source_id TEXT NOT NULL REFERENCES evidence_sources(evidence_source_id) ON DELETE CASCADE,
    anchor_type TEXT NOT NULL,
    locator TEXT NOT NULL,
    paraphrase TEXT NOT NULL,
    verbatim_quote TEXT,
    created_at TEXT NOT NULL,
    UNIQUE (evidence_source_id, anchor_type, locator)
);

CREATE TABLE entities (
    entity_id TEXT PRIMARY KEY,
    entity_type TEXT NOT NULL REFERENCES entity_type_vocabulary(entity_type),
    entity_subtypes TEXT NOT NULL DEFAULT '[]',
    canonical_name TEXT NOT NULL,
    description TEXT,
    jurisdictions TEXT NOT NULL,
    tags TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL CHECK (status IN ('current', 'former', 'defunct', 'proposed', 'historical', 'unknown')),
    valid_from TEXT,
    valid_to TEXT,
    review_status TEXT NOT NULL CHECK (review_status IN ('proposed', 'verified', 'disputed', 'rejected', 'superseded')),
    confidence TEXT NOT NULL CHECK (confidence IN ('high', 'medium', 'low')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    notes TEXT,
    CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from)
);

CREATE INDEX entities_name_idx ON entities (canonical_name COLLATE NOCASE);
CREATE INDEX entities_type_idx ON entities (entity_type);

CREATE TABLE entity_aliases (
    alias_id TEXT PRIMARY KEY,
    entity_id TEXT NOT NULL REFERENCES entities(entity_id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    normalized_name TEXT NOT NULL,
    alias_type TEXT NOT NULL,
    valid_from TEXT,
    valid_to TEXT,
    created_at TEXT NOT NULL,
    CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from),
    UNIQUE (entity_id, normalized_name, alias_type, valid_from)
);

CREATE INDEX entity_aliases_normalized_idx ON entity_aliases (normalized_name);

CREATE TABLE external_identifiers (
    external_identifier_id TEXT PRIMARY KEY,
    entity_id TEXT NOT NULL REFERENCES entities(entity_id) ON DELETE CASCADE,
    system TEXT NOT NULL,
    value TEXT NOT NULL,
    normalized_value TEXT NOT NULL,
    valid_from TEXT,
    valid_to TEXT,
    created_at TEXT NOT NULL,
    CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from),
    UNIQUE (system, normalized_value, entity_id)
);

CREATE INDEX external_identifiers_lookup_idx ON external_identifiers (system, normalized_value);

CREATE TABLE events (
    event_id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    event_date TEXT,
    event_end_date TEXT,
    date_precision TEXT NOT NULL,
    decision_stage TEXT REFERENCES decision_stage_vocabulary(stage),
    jurisdictions TEXT NOT NULL,
    outcome_status TEXT NOT NULL,
    review_status TEXT NOT NULL,
    confidence TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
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
    relationship_id TEXT PRIMARY KEY,
    subject_id TEXT NOT NULL REFERENCES entities(entity_id),
    predicate TEXT NOT NULL REFERENCES predicate_vocabulary(predicate),
    object_id TEXT NOT NULL REFERENCES entities(entity_id),
    valid_from TEXT,
    valid_to TEXT,
    recorded_at TEXT NOT NULL,
    superseded_at TEXT,
    jurisdictions TEXT NOT NULL,
    reform_id TEXT REFERENCES entities(entity_id),
    assertion_type TEXT NOT NULL,
    review_status TEXT NOT NULL,
    confidence TEXT NOT NULL,
    resistance_channels TEXT NOT NULL DEFAULT '[]',
    decision_stages TEXT NOT NULL DEFAULT '[]',
    qualifiers TEXT NOT NULL DEFAULT '{}',
    derivation_rule TEXT,
    input_record_ids TEXT NOT NULL DEFAULT '[]',
    hypothesis_text TEXT,
    falsification_condition TEXT,
    alternative_explanations TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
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
    record_kind TEXT NOT NULL,
    record_id TEXT NOT NULL,
    evidence_source_id TEXT NOT NULL,
    anchor_id TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (record_kind, record_id, evidence_source_id, anchor_id)
);

CREATE TABLE ingest_runs (
    ingest_run_id TEXT PRIMARY KEY,
    adapter_name TEXT NOT NULL,
    adapter_version TEXT NOT NULL,
    snapshot_id TEXT NOT NULL REFERENCES source_snapshots(snapshot_id),
    started_at TEXT NOT NULL,
    completed_at TEXT,
    status TEXT NOT NULL,
    counts TEXT NOT NULL DEFAULT '{}',
    error TEXT,
    UNIQUE (adapter_name, adapter_version, snapshot_id)
);

CREATE TABLE source_records (
    source_record_id TEXT PRIMARY KEY,
    ingest_run_id TEXT NOT NULL REFERENCES ingest_runs(ingest_run_id) ON DELETE CASCADE,
    source_external_key TEXT NOT NULL,
    proposed_record_type TEXT NOT NULL,
    payload TEXT NOT NULL,
    resolution_status TEXT NOT NULL,
    canonical_record_id TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE (ingest_run_id, source_external_key, proposed_record_type)
);

CREATE TABLE identity_resolutions (
    resolution_id TEXT PRIMARY KEY,
    source_record_id TEXT NOT NULL REFERENCES source_records(source_record_id) ON DELETE CASCADE,
    method TEXT NOT NULL,
    canonical_entity_id TEXT REFERENCES entities(entity_id),
    confidence TEXT NOT NULL,
    reviewer TEXT,
    resolved_at TEXT NOT NULL,
    rationale TEXT NOT NULL,
    UNIQUE (source_record_id, method, canonical_entity_id)
);

CREATE TABLE review_queue (
    queue_item_id TEXT PRIMARY KEY,
    queue_type TEXT NOT NULL,
    source_record_id TEXT REFERENCES source_records(source_record_id) ON DELETE CASCADE,
    proposed_action TEXT NOT NULL,
    reason_code TEXT NOT NULL,
    priority TEXT NOT NULL,
    payload TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    resolved_at TEXT,
    resolved_by TEXT,
    resolution_notes TEXT
);

CREATE INDEX review_queue_open_idx ON review_queue (status, priority, queue_type);

CREATE TABLE export_runs (
    export_run_id TEXT PRIMARY KEY,
    snapshot_date TEXT NOT NULL,
    created_at TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    storage_path TEXT NOT NULL,
    record_counts TEXT NOT NULL
);
