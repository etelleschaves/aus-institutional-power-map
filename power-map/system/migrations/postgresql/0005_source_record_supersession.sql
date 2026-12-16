BEGIN;

ALTER TABLE source_records
DROP CONSTRAINT source_records_resolution_status_check;

ALTER TABLE source_records
ADD CONSTRAINT source_records_resolution_status_check
CHECK (
    resolution_status IN (
        'parsed', 'matched', 'unmatched', 'created', 'rejected', 'superseded', 'error'
    )
);

UPDATE source_records AS sr
SET resolution_status = 'superseded',
    updated_at = COALESCE(q.resolved_at, sr.updated_at)
FROM review_queue AS q
WHERE q.source_record_id = sr.source_record_id
  AND q.status = 'superseded'
  AND sr.resolution_status IN ('parsed', 'unmatched');

INSERT INTO schema_migrations(version)
VALUES ('0005_source_record_supersession')
ON CONFLICT (version) DO NOTHING;

COMMIT;
