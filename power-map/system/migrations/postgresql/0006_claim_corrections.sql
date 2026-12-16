BEGIN;

DO $$
DECLARE
    semantic_constraint TEXT;
BEGIN
    SELECT c.conname INTO semantic_constraint
    FROM pg_constraint c
    JOIN pg_class t ON t.oid = c.conrelid
    JOIN pg_namespace n ON n.oid = t.relnamespace
    WHERE n.nspname = current_schema()
      AND t.relname = 'claims'
      AND c.contype = 'u'
      AND pg_get_constraintdef(c.oid) =
          'UNIQUE (claimant_id, component_id, submission_event_id, claim_kind)';

    IF semantic_constraint IS NOT NULL THEN
        EXECUTE format('ALTER TABLE claims DROP CONSTRAINT %I', semantic_constraint);
    END IF;
END $$;

CREATE UNIQUE INDEX claims_active_semantic_key_idx
ON claims (
    claimant_id,
    component_id,
    COALESCE(submission_event_id, ''),
    claim_kind
)
WHERE review_status <> 'superseded';

CREATE TABLE claim_corrections (
    correction_id TEXT PRIMARY KEY CHECK (correction_id ~ '^cor-[a-f0-9]{32}$'),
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
    approved_at TIMESTAMPTZ NOT NULL,
    authorization_note TEXT NOT NULL,
    predecessor_sha256 TEXT NOT NULL CHECK (predecessor_sha256 ~ '^[a-f0-9]{64}$'),
    replacement_sha256 TEXT NOT NULL CHECK (replacement_sha256 ~ '^[a-f0-9]{64}$'),
    manifest_sha256 TEXT NOT NULL CHECK (manifest_sha256 ~ '^[a-f0-9]{64}$'),
    applied_at TIMESTAMPTZ NOT NULL,
    CHECK (predecessor_claim_id <> replacement_claim_id)
);

INSERT INTO schema_migrations(version)
VALUES ('0006_claim_corrections')
ON CONFLICT (version) DO NOTHING;

COMMIT;
