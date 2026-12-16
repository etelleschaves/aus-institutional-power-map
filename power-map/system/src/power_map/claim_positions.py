"""Approved reform-component manifests and their canonical database loader."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .db import Database, transactional
from .ids import normalize_external_id, reform_component_id


COMPONENT_MANIFEST_VERSION = "0.1.0"


def load_component_manifest(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _resolve_external_entity(
    connection: Database,
    identifiers: list[dict[str, str]],
) -> str:
    matches: set[str] = set()
    for identifier in identifiers:
        rows = connection.execute(
            """
            SELECT entity_id FROM external_identifiers
            WHERE system = ? AND normalized_value = ?
            """,
            (
                identifier["system"],
                normalize_external_id(identifier["system"], identifier["value"]),
            ),
        ).fetchall()
        matches.update(row["entity_id"] for row in rows)
    if len(matches) != 1:
        raise ValueError("Reform reference must resolve to exactly one canonical entity")
    entity_id = next(iter(matches))
    row = connection.execute(
        "SELECT entity_type FROM entities WHERE entity_id = ?", (entity_id,)
    ).fetchone()
    if not row or row["entity_type"] != "reform":
        raise ValueError("Component manifest reference did not resolve to a reform")
    return entity_id


@transactional
def load_reform_components(
    connection: Database,
    manifest: dict[str, Any],
    *,
    loaded_at: str,
) -> list[str]:
    if manifest.get("component_manifest_version") != COMPONENT_MANIFEST_VERSION:
        raise ValueError(
            f"Unsupported component manifest version {manifest.get('component_manifest_version')!r}"
        )
    if manifest.get("status") != "approved":
        raise ValueError("Component manifest must be approved before loading")
    approval = manifest.get("approval") or {}
    if not approval.get("reviewer") or not approval.get("approved_at") or not approval.get(
        "authorization_note"
    ):
        raise ValueError("Approved component manifest is missing approval metadata")
    components = manifest.get("components")
    if not isinstance(components, list) or not components:
        raise ValueError("Component manifest contains no components")

    reform_id = _resolve_external_entity(connection, manifest.get("reform_external_ids", []))
    evidence_source_id = manifest.get("evidence_source_id")
    if not connection.execute(
        "SELECT 1 FROM evidence_sources WHERE evidence_source_id = ?", (evidence_source_id,)
    ).fetchone():
        raise ValueError(f"Unknown evidence source {evidence_source_id}")

    keys = [component.get("component_key") for component in components]
    orders = [component.get("sort_order") for component in components]
    if None in keys or len(set(keys)) != len(keys):
        raise ValueError("Component keys must be present and unique")
    if None in orders or len(set(orders)) != len(orders):
        raise ValueError("Component sort orders must be present and unique")

    written: list[str] = []
    for component in components:
        locator = component.get("anchor_locator")
        anchors = connection.execute(
            """
            SELECT anchor_id FROM evidence_anchors
            WHERE evidence_source_id = ? AND locator = ?
            """,
            (evidence_source_id, locator),
        ).fetchall()
        if len(anchors) != 1:
            raise ValueError(
                f"Component {component['component_key']} anchor must resolve exactly once"
            )
        component_id = reform_component_id(reform_id, component["component_key"])
        connection.execute(
            """
            INSERT INTO reform_components(
                component_id, reform_id, component_key, name, description,
                sort_order, status, review_status, source_anchor_id,
                created_at, updated_at, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (component_id) DO UPDATE SET
                name = excluded.name,
                description = excluded.description,
                sort_order = excluded.sort_order,
                status = excluded.status,
                review_status = excluded.review_status,
                source_anchor_id = excluded.source_anchor_id,
                updated_at = excluded.updated_at,
                notes = excluded.notes
            """,
            (
                component_id,
                reform_id,
                component["component_key"],
                component["name"],
                component.get("description"),
                component["sort_order"],
                component.get("status", "proposed"),
                "verified",
                anchors[0]["anchor_id"],
                loaded_at,
                loaded_at,
                approval["authorization_note"],
            ),
        )
        written.append(component_id)
    return written
