BEGIN;

ALTER TABLE evidence_anchors
ADD COLUMN extracted_text TEXT;

CREATE INDEX evidence_anchors_search_idx
ON evidence_anchors
USING GIN (
    to_tsvector(
        'english',
        coalesce(locator, '') || ' ' || coalesce(paraphrase, '') || ' ' || coalesce(extracted_text, '')
    )
);

ALTER TABLE events
ADD COLUMN attributes JSONB NOT NULL DEFAULT '{}'::jsonb;

INSERT INTO schema_migrations(version)
VALUES ('0003_policy_evidence')
ON CONFLICT (version) DO NOTHING;

COMMIT;
