BEGIN;

INSERT INTO entity_type_vocabulary(entity_type, definition)
VALUES ('product', 'Canonical top-level entity type: product')
ON CONFLICT (entity_type) DO UPDATE SET definition = excluded.definition;

INSERT INTO predicate_vocabulary(predicate, definition, subject_types, object_types)
VALUES (
    'OFFERS',
    'The subject makes the product available under a documented registration, authorisation or formal product arrangement.',
    '["organisation"]'::jsonb,
    '["product"]'::jsonb
)
ON CONFLICT (predicate) DO UPDATE SET
    definition = excluded.definition,
    subject_types = excluded.subject_types,
    object_types = excluded.object_types;

UPDATE predicate_vocabulary
SET object_types = '["organisation","scheme","product","asset","reform","place"]'::jsonb
WHERE predicate = 'RESPONSIBLE_FOR';

UPDATE predicate_vocabulary
SET object_types = '["organisation","person","scheme","product","asset"]'::jsonb
WHERE predicate = 'REGULATES';

UPDATE source_catalog
SET external_identifiers = '["RSE_licensee_ID","RSE_ID","ABN","Product_Unique_Identifier"]'::jsonb
WHERE catalog_source_id = 'src-apra-super-register';

INSERT INTO schema_migrations(version)
VALUES ('0002_product_ontology')
ON CONFLICT (version) DO NOTHING;

COMMIT;

