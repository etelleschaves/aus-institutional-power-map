PRAGMA foreign_keys = OFF;

BEGIN;

ALTER TABLE claim_evidence RENAME TO claim_evidence_0006_old;
ALTER TABLE claims RENAME TO claims_0006_old;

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
    CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from)
);

INSERT INTO claims(
    claim_id, claimant_id, reform_id, component_id, submission_event_id,
    claim_kind, stance, statement, reasons, valid_from, valid_to,
    assertion_type, review_status, confidence, created_at, updated_at, notes
)
SELECT
    claim_id, claimant_id, reform_id, component_id, submission_event_id,
    claim_kind, stance, statement, reasons, valid_from, valid_to,
    assertion_type, review_status, confidence, created_at, updated_at, notes
FROM claims_0006_old;

CREATE TABLE claim_evidence (
    claim_id TEXT NOT NULL REFERENCES claims(claim_id) ON DELETE CASCADE,
    evidence_source_id TEXT NOT NULL REFERENCES evidence_sources(evidence_source_id),
    anchor_id TEXT NOT NULL REFERENCES evidence_anchors(anchor_id),
    PRIMARY KEY (claim_id, evidence_source_id, anchor_id)
);

INSERT INTO claim_evidence(claim_id, evidence_source_id, anchor_id)
SELECT claim_id, evidence_source_id, anchor_id
FROM claim_evidence_0006_old;

DROP TABLE claim_evidence_0006_old;
DROP TABLE claims_0006_old;

CREATE INDEX claims_reform_component_idx
ON claims (reform_id, component_id, stance);

CREATE INDEX claims_claimant_idx
ON claims (claimant_id, valid_from);

CREATE UNIQUE INDEX claims_active_semantic_key_idx
ON claims (
    claimant_id,
    component_id,
    COALESCE(submission_event_id, ''),
    claim_kind
)
WHERE review_status <> 'superseded';

CREATE TABLE claim_corrections (
    correction_id TEXT PRIMARY KEY CHECK (correction_id GLOB 'cor-[0-9a-f]*' AND length(correction_id) = 36),
    predecessor_claim_id TEXT NOT NULL UNIQUE REFERENCES claims(claim_id),
    replacement_claim_id TEXT NOT NULL UNIQUE REFERENCES claims(claim_id),
    reason_code TEXT NOT NULL CHECK (reason_code IN (
        'adjudication_correction',
        'evidence_correction',
        'identity_correction',
        'interpretation_correction',
        'scope_correction',
        'other'
    )),
    rationale TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    approved_at TEXT NOT NULL,
    authorization_note TEXT NOT NULL,
    predecessor_sha256 TEXT NOT NULL CHECK (length(predecessor_sha256) = 64),
    replacement_sha256 TEXT NOT NULL CHECK (length(replacement_sha256) = 64),
    manifest_sha256 TEXT NOT NULL CHECK (length(manifest_sha256) = 64),
    applied_at TEXT NOT NULL,
    CHECK (predecessor_claim_id <> replacement_claim_id)
);

COMMIT;

PRAGMA foreign_keys = ON;
