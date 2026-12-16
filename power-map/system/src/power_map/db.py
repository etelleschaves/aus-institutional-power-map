"""Database connection, migrations, and shared seed loaders.

PostgreSQL is the canonical runtime. SQLite mirrors the logical schema for fast,
deterministic local verification. Application modules use ``Database`` so SQL,
row access, JSON values, and transactions behave consistently on both engines.
"""

from __future__ import annotations

import json
import re
import sqlite3
from datetime import date, datetime, timezone
from functools import wraps
from pathlib import Path
from typing import Any, Callable, Optional, Sequence, Union


SYSTEM_ROOT = Path(__file__).resolve().parents[2]
POWER_MAP_ROOT = SYSTEM_ROOT.parent
DatabaseTarget = Union[Path, str]
POSTGRES_URL_PREFIXES = ("postgresql://", "postgres://")


def normalize_json_value(value: Any) -> Any:
    """Return a backend-neutral, deterministically serializable value."""
    if isinstance(value, datetime):
        if value.tzinfo is not None:
            value = value.astimezone(timezone.utc)
            return value.replace(microsecond=0).isoformat().replace("+00:00", "Z")
        return value.replace(microsecond=0).isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, dict):
        return {str(key): normalize_json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [normalize_json_value(item) for item in value]
    return value


def canonical_json(value: Any) -> str:
    return json.dumps(
        normalize_json_value(value),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def decode_json(value: Any) -> Any:
    """Decode SQLite JSON text while leaving PostgreSQL JSONB values intact."""
    if isinstance(value, str):
        return json.loads(value)
    return value


def _postgres_target(target: DatabaseTarget) -> bool:
    return isinstance(target, str) and target.startswith(POSTGRES_URL_PREFIXES)


class Database:
    """Small DB-API repository boundary shared by both supported backends."""

    def __init__(self, raw_connection: Any, backend: str):
        self.raw_connection = raw_connection
        self.backend = backend

    def _sql(self, statement: str) -> str:
        if self.backend == "postgresql":
            # Project SQL reserves question marks for positional parameters and
            # does not use PostgreSQL's JSON question-mark operators.
            return statement.replace("?", "%s")
        return statement

    def execute(self, statement: str, parameters: Sequence[Any] = ()) -> Any:
        return self.raw_connection.execute(self._sql(statement), tuple(parameters))

    def executescript(self, script: str) -> None:
        if self.backend != "sqlite":
            raise RuntimeError("executescript is only available on the SQLite mirror")
        self.raw_connection.executescript(script)

    def json(self, value: Any) -> Any:
        normalized = normalize_json_value(value)
        if self.backend == "postgresql":
            try:
                from psycopg.types.json import Jsonb
            except ImportError as exc:  # pragma: no cover - configuration failure
                raise RuntimeError(
                    "PostgreSQL support requires the 'postgres' project extra"
                ) from exc
            return Jsonb(normalized)
        return canonical_json(normalized)

    def commit(self) -> None:
        self.raw_connection.commit()

    def rollback(self) -> None:
        self.raw_connection.rollback()

    def close(self) -> None:
        self.raw_connection.close()


def transactional(function: Callable[..., Any]) -> Callable[..., Any]:
    """Commit one repository operation or roll it back completely on error."""
    @wraps(function)
    def wrapped(connection: Database, *args: Any, **kwargs: Any) -> Any:
        try:
            result = function(connection, *args, **kwargs)
        except Exception:
            connection.rollback()
            raise
        connection.commit()
        return result

    return wrapped


def connect_sqlite(path: Path) -> Database:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = sqlite3.connect(str(path))
    raw.row_factory = sqlite3.Row
    raw.execute("PRAGMA foreign_keys = ON")
    return Database(raw, "sqlite")


def connect_postgresql(dsn: str, *, schema: Optional[str] = None) -> Database:
    try:
        import psycopg
        from psycopg import sql
        from psycopg.rows import dict_row
    except ImportError as exc:
        raise RuntimeError(
            "PostgreSQL support requires Python 3.10+ and `pip install -e '.[postgres]'`"
        ) from exc

    raw = psycopg.connect(dsn, row_factory=dict_row)
    if schema:
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", schema):
            raw.close()
            raise ValueError(f"Unsafe PostgreSQL schema name: {schema!r}")
        raw.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
        raw.commit()
    return Database(raw, "postgresql")


def connect(target: DatabaseTarget, *, schema: Optional[str] = None) -> Database:
    if _postgres_target(target):
        return connect_postgresql(str(target), schema=schema)
    return connect_sqlite(Path(target))


def apply_sqlite_migrations(connection: Database, *, applied_at: str) -> None:
    migration_dir = SYSTEM_ROOT / "migrations" / "sqlite"
    for path in sorted(migration_dir.glob("*.sql")):
        version = path.stem
        table_exists = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='schema_migrations'"
        ).fetchone()
        if table_exists and connection.execute(
            "SELECT 1 FROM schema_migrations WHERE version = ?", (version,)
        ).fetchone():
            continue
        connection.executescript(path.read_text(encoding="utf-8"))
        connection.execute(
            "INSERT INTO schema_migrations(version, applied_at) VALUES (?, ?) ON CONFLICT DO NOTHING",
            (version, applied_at),
        )
        connection.commit()


def apply_postgresql_migrations(connection: Database) -> None:
    """Apply unapplied PostgreSQL SQL files using Psycopg's simple protocol."""
    raw = connection.raw_connection
    migration_dir = SYSTEM_ROOT / "migrations" / "postgresql"
    table_exists = connection.execute("SELECT to_regclass('schema_migrations') AS name").fetchone()[
        "name"
    ]
    applied = set()
    if table_exists:
        applied = {
            row["version"]
            for row in connection.execute("SELECT version FROM schema_migrations").fetchall()
        }
    raw.commit()

    previous_autocommit = raw.autocommit
    raw.autocommit = True
    try:
        for path in sorted(migration_dir.glob("*.sql")):
            if path.stem in applied:
                continue
            with raw.cursor() as cursor:
                cursor.execute(path.read_text(encoding="utf-8"), prepare=False)
    except Exception:
        raw.rollback()
        raise
    finally:
        raw.autocommit = previous_autocommit


@transactional
def load_vocabularies(connection: Database) -> None:
    vocabulary = json.loads(
        (POWER_MAP_ROOT / "01-ontology" / "controlled-vocabulary.v0.2.0.json").read_text(
            encoding="utf-8"
        )
    )
    for entity_type in vocabulary["entity_types"]:
        connection.execute(
            """
            INSERT INTO entity_type_vocabulary(entity_type, definition)
            VALUES (?, ?) ON CONFLICT DO NOTHING
            """,
            (entity_type, f"Canonical top-level entity type: {entity_type}"),
        )
    for predicate in vocabulary["predicates"]:
        connection.execute(
            """
            INSERT INTO predicate_vocabulary(
                predicate, definition, subject_types, object_types
            ) VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING
            """,
            (
                predicate["name"],
                predicate["description"],
                connection.json(predicate["subject_types"]),
                connection.json(predicate["object_types"]),
            ),
        )
    for channel in vocabulary["resistance_channels"]:
        connection.execute(
            "INSERT INTO resistance_channel_vocabulary(channel) VALUES (?) ON CONFLICT DO NOTHING",
            (channel,),
        )
    for ordinal, stage in enumerate(vocabulary["decision_stages"], start=1):
        connection.execute(
            """
            INSERT INTO decision_stage_vocabulary(stage, ordinal)
            VALUES (?, ?) ON CONFLICT DO NOTHING
            """,
            (stage, ordinal),
        )


@transactional
def load_source_catalog(connection: Database, *, loaded_at: str) -> None:
    inventory = json.loads(
        (POWER_MAP_ROOT / "02-sources" / "source-inventory.v0.1.0.json").read_text(
            encoding="utf-8"
        )
    )
    for source in inventory["sources"]:
        connection.execute(
            """
            INSERT INTO source_catalog(
                catalog_source_id, name, source_family, publisher, canonical_url,
                jurisdictions, coverage_scope, evidence_tier, access_method,
                update_expectation, archive_policy, priority, external_identifiers,
                defines_coverage_universe, inventory_version, loaded_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (catalog_source_id) DO UPDATE SET
                name = excluded.name,
                source_family = excluded.source_family,
                publisher = excluded.publisher,
                canonical_url = excluded.canonical_url,
                jurisdictions = excluded.jurisdictions,
                coverage_scope = excluded.coverage_scope,
                evidence_tier = excluded.evidence_tier,
                access_method = excluded.access_method,
                update_expectation = excluded.update_expectation,
                archive_policy = excluded.archive_policy,
                priority = excluded.priority,
                external_identifiers = excluded.external_identifiers,
                defines_coverage_universe = excluded.defines_coverage_universe,
                inventory_version = excluded.inventory_version,
                loaded_at = excluded.loaded_at
            """,
            (
                source["source_id"],
                source["name"],
                source["source_family"],
                source["publisher"],
                source["canonical_url"],
                connection.json(source["jurisdictions"]),
                source["coverage_scope"],
                source["evidence_tier"],
                source["access_method"],
                source["update_expectation"],
                source["archive_policy"],
                source["priority"],
                connection.json(source["external_identifiers"]),
                bool(source["defines_coverage_universe"]),
                inventory["inventory_version"],
                loaded_at,
            ),
        )


def initialize(
    target: DatabaseTarget,
    *,
    timestamp: str,
    schema: Optional[str] = None,
) -> Database:
    connection = connect(target, schema=schema)
    try:
        if connection.backend == "postgresql":
            apply_postgresql_migrations(connection)
        else:
            apply_sqlite_migrations(connection, applied_at=timestamp)
        load_vocabularies(connection)
        load_source_catalog(connection, loaded_at=timestamp)
    except Exception:
        connection.rollback()
        connection.close()
        raise
    return connection
