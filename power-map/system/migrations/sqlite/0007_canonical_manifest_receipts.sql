CREATE TABLE canonical_manifest_receipts (
    manifest_id TEXT PRIMARY KEY,
    manifest_sha256 TEXT NOT NULL UNIQUE CHECK (length(manifest_sha256) = 64),
    receipt_sha256 TEXT NOT NULL CHECK (length(receipt_sha256) = 64),
    applied_at TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    payload TEXT NOT NULL
);
