#!/usr/bin/env python3
"""Build the review-ready AusTender manifest without changing canonical data."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from power_map.austender_manifest import write_package
from power_map.db import connect


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_OUTPUT = (
    PROJECT_ROOT
    / "power-map/08-procurement-consulting/review/outputs/austender-approved-manifest"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database-url",
        default="postgresql:///maw_aus_power_map",
        help="Canonical database used only for read-only drift and conflict checks.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Directory for the manifest, exclusion ledger, validation and report.",
    )
    parser.add_argument(
        "--generated-at",
        default="2026-09-24T18:00:00Z",
        help="Fixed RFC 3339 timestamp used in deterministic output records.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_dir = args.output.resolve()
    connection = connect(args.database_url)
    try:
        if connection.backend != "postgresql":
            raise ValueError("The dry run must validate against canonical PostgreSQL state")
        connection.execute("SET TRANSACTION READ ONLY")
        result = write_package(
            connection,
            root=PROJECT_ROOT,
            output_dir=output_dir,
            generated_at=args.generated_at,
        )
        connection.rollback()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

    summary = {
        "status": result["validation"]["status"],
        "canonical_write_performed": result["validation"]["canonical_write_performed"],
        "counts": result["manifest"]["counts"],
        "paths": {
            name: str(path.relative_to(PROJECT_ROOT))
            for name, path in result["paths"].items()
        },
    }
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2))
    return 0 if result["validation"]["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
