-- SQLite's source_records resolution_status is unconstrained, so no table rebuild is required.
UPDATE source_records
SET resolution_status = 'superseded',
    updated_at = COALESCE(
        (
            SELECT resolved_at
            FROM review_queue
            WHERE review_queue.source_record_id = source_records.source_record_id
              AND review_queue.status = 'superseded'
            LIMIT 1
        ),
        updated_at
    )
WHERE resolution_status IN ('parsed', 'unmatched')
  AND source_record_id IN (
      SELECT source_record_id
      FROM review_queue
      WHERE status = 'superseded' AND source_record_id IS NOT NULL
  );
