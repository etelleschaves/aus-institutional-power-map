BEGIN;

CREATE TABLE canonical_manifest_receipts (
    manifest_id TEXT PRIMARY KEY,
    manifest_sha256 TEXT NOT NULL UNIQUE CHECK (manifest_sha256 ~ '^[a-f0-9]{64}$'),
    receipt_sha256 TEXT NOT NULL CHECK (receipt_sha256 ~ '^[a-f0-9]{64}$'),
    applied_at TIMESTAMPTZ NOT NULL,
    reviewer TEXT NOT NULL,
    payload JSONB NOT NULL
);

INSERT INTO schema_migrations(version)
VALUES ('0007_canonical_manifest_receipts');

COMMIT;
