\set ON_ERROR_STOP on

DO $$
DECLARE
    expected_tables TEXT[] := ARRAY[
        'schema_migrations',
        'entity_type_vocabulary',
        'predicate_vocabulary',
        'resistance_channel_vocabulary',
        'decision_stage_vocabulary',
        'source_catalog',
        'evidence_sources',
        'source_snapshots',
        'evidence_anchors',
        'entities',
        'entity_aliases',
        'external_identifiers',
        'events',
        'event_participants',
        'event_reforms',
        'relationships',
        'relationship_events',
        'record_evidence',
        'ingest_runs',
        'source_records',
        'identity_resolutions',
        'review_queue',
        'export_runs'
    ];
    missing_tables TEXT[];
BEGIN
    SELECT array_agg(expected.table_name ORDER BY expected.table_name)
    INTO missing_tables
    FROM unnest(expected_tables) AS expected(table_name)
    LEFT JOIN information_schema.tables actual
      ON actual.table_schema = current_schema()
     AND actual.table_name = expected.table_name
    WHERE actual.table_name IS NULL;

    IF missing_tables IS NOT NULL THEN
        RAISE EXCEPTION 'Missing Phase 1 tables: %', missing_tables;
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM schema_migrations WHERE version = '0001_initial'
    ) THEN
        RAISE EXCEPTION 'Migration 0001_initial was not recorded';
    END IF;
END $$;

BEGIN;

INSERT INTO entity_type_vocabulary(entity_type, definition)
VALUES ('organisation', 'PostgreSQL smoke-test type');

DO $$
BEGIN
    BEGIN
        INSERT INTO entities(
            entity_id, entity_type, entity_subtypes, canonical_name,
            jurisdictions, tags, status, review_status, confidence,
            created_at, updated_at
        ) VALUES (
            'ent-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
            'organisation',
            '[]'::jsonb,
            'Invalid status sentinel',
            '["AU-COMMONWEALTH"]'::jsonb,
            '[]'::jsonb,
            'invalid-status',
            'verified',
            'high',
            CURRENT_TIMESTAMP,
            CURRENT_TIMESTAMP
        );
        RAISE EXCEPTION 'entities.status constraint did not reject an invalid value';
    EXCEPTION
        WHEN check_violation THEN NULL;
    END;
END $$;

ROLLBACK;
