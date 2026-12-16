ALTER TABLE evidence_anchors
ADD COLUMN extracted_text TEXT;

CREATE INDEX evidence_anchors_locator_idx
ON evidence_anchors(locator);

ALTER TABLE events
ADD COLUMN attributes TEXT NOT NULL DEFAULT '{}';
