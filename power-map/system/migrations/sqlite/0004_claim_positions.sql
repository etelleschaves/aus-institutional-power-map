CREATE TABLE reform_components (
    component_id TEXT PRIMARY KEY,
    reform_id TEXT NOT NULL REFERENCES entities(entity_id),
    component_key TEXT NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    sort_order INTEGER NOT NULL CHECK (sort_order > 0),
    status TEXT NOT NULL CHECK (status IN ('proposed', 'adopted', 'rejected', 'withdrawn', 'superseded')),
    review_status TEXT NOT NULL CHECK (review_status IN ('proposed', 'verified', 'disputed', 'rejected', 'superseded')),
    source_anchor_id TEXT NOT NULL REFERENCES evidence_anchors(anchor_id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    notes TEXT,
    UNIQUE (reform_id, component_key),
    UNIQUE (reform_id, sort_order)
);

CREATE INDEX reform_components_reform_idx
ON reform_components (reform_id, sort_order);

CREATE TABLE claims (
    claim_id TEXT PRIMARY KEY,
    claimant_id TEXT NOT NULL REFERENCES entities(entity_id),
    reform_id TEXT NOT NULL REFERENCES entities(entity_id),
    component_id TEXT NOT NULL REFERENCES reform_components(component_id),
    submission_event_id TEXT REFERENCES events(event_id),
    claim_kind TEXT NOT NULL CHECK (claim_kind IN ('position', 'recommendation', 'diagnosis', 'prediction')),
    stance TEXT NOT NULL CHECK (stance IN ('supports', 'opposes', 'mixed', 'conditional', 'neutral', 'unclear')),
    statement TEXT NOT NULL,
    reasons TEXT NOT NULL DEFAULT '[]',
    valid_from TEXT,
    valid_to TEXT,
    assertion_type TEXT NOT NULL CHECK (assertion_type IN ('observed', 'declared', 'derived', 'hypothesis')),
    review_status TEXT NOT NULL CHECK (review_status IN ('proposed', 'verified', 'disputed', 'rejected', 'superseded')),
    confidence TEXT NOT NULL CHECK (confidence IN ('high', 'medium', 'low')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    notes TEXT,
    CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from),
    UNIQUE (claimant_id, component_id, submission_event_id, claim_kind)
);

CREATE INDEX claims_reform_component_idx
ON claims (reform_id, component_id, stance);

CREATE INDEX claims_claimant_idx
ON claims (claimant_id, valid_from);

CREATE TABLE claim_evidence (
    claim_id TEXT NOT NULL REFERENCES claims(claim_id) ON DELETE CASCADE,
    evidence_source_id TEXT NOT NULL REFERENCES evidence_sources(evidence_source_id),
    anchor_id TEXT NOT NULL REFERENCES evidence_anchors(anchor_id),
    PRIMARY KEY (claim_id, evidence_source_id, anchor_id)
);
