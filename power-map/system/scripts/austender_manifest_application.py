#!/usr/bin/env python3
"""Approve, preflight or apply the governed AusTender canonicalization manifest."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from power_map.austender_apply import (
    _write_json,
    apply_approved_manifest,
    approve_manifest,
    post_ingest_verification_markdown,
    preflight_application,
    preflight_markdown,
    verify_applied_manifest,
)
from power_map.db import connect


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REVIEW_OUTPUT = (
    PROJECT_ROOT
    / "power-map/08-procurement-consulting/review/outputs/austender-approved-manifest"
)
READINESS_OUTPUT = (
    PROJECT_ROOT
    / "power-map/08-procurement-consulting/review/outputs/austender-application-readiness"
)
REVIEW_MANIFEST = REVIEW_OUTPUT / "austender-procurement-manifest.review-ready.2026-09-25.json"
REVIEW_VALIDATION = REVIEW_OUTPUT / "austender-procurement-dry-run-validation.2026-09-25.json"
REVIEW_LOCK = REVIEW_OUTPUT / "austender-procurement-package-lock.2026-09-25.json"
EXCLUSION = REVIEW_OUTPUT / "austender-procurement-exclusions.2026-09-25.json"
APPROVED_MANIFEST = READINESS_OUTPUT / "austender-procurement-manifest.approved.2026-09-26.json"
APPROVAL_RECORD = READINESS_OUTPUT / "austender-procurement-approval.2026-09-26.json"
PREFLIGHT_JSON = READINESS_OUTPUT / "austender-procurement-application-preflight.2026-09-26.json"
PREFLIGHT_MD = READINESS_OUTPUT / "austender-procurement-application-preflight.2026-09-26.md"
RECEIPT = READINESS_OUTPUT / "austender-procurement-application-receipt.2026-09-26.json"
VERIFICATION_JSON = (
    READINESS_OUTPUT / "austender-procurement-post-ingest-verification.2026-09-26.json"
)
VERIFICATION_MD = (
    READINESS_OUTPUT / "austender-procurement-post-ingest-verification.2026-09-26.md"
)


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    approve = commands.add_parser("approve", help="Create the immutable approved manifest")
    approve.add_argument("--reviewer", required=True)
    approve.add_argument("--approved-at", required=True)
    approve.add_argument("--authorization-note", required=True)

    preflight = commands.add_parser("preflight", help="Run read-only live-state checks")
    preflight.add_argument("--database-url", default="postgresql:///maw_aus_power_map")
    preflight.add_argument("--generated-at", default=None)

    verify = commands.add_parser("verify", help="Verify a completed application read-only")
    verify.add_argument("--database-url", default="postgresql:///maw_aus_power_map")
    verify.add_argument("--generated-at", default=None)

    apply = commands.add_parser("apply", help="Apply only after exact separate confirmation")
    apply.add_argument("--database-url", default="postgresql:///maw_aus_power_map")
    apply.add_argument("--confirmation-token", required=True)
    apply.add_argument("--applied-at", default=None)
    return root


def main() -> int:
    args = parser().parse_args()
    if args.command == "approve":
        result = approve_manifest(
            root=PROJECT_ROOT,
            review_manifest_path=REVIEW_MANIFEST,
            validation_path=REVIEW_VALIDATION,
            package_lock_path=REVIEW_LOCK,
            approved_manifest_path=APPROVED_MANIFEST,
            approval_record_path=APPROVAL_RECORD,
            reviewer=args.reviewer,
            approved_at=args.approved_at,
            authorization_note=args.authorization_note,
        )
        print(
            json.dumps(
                {
                    "status": "approved_manifest_prepared",
                    "manifest_id": result["manifest"]["manifest_id"],
                    "manifest_sha256": result["manifest_sha256"],
                    "approved_manifest": str(APPROVED_MANIFEST.relative_to(PROJECT_ROOT)),
                    "approval_record": str(APPROVAL_RECORD.relative_to(PROJECT_ROOT)),
                    "canonical_write_performed": False,
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0

    connection = connect(args.database_url)
    try:
        if connection.backend != "postgresql":
            raise ValueError("Canonical application commands require PostgreSQL")
        if args.command == "preflight":
            connection.execute("SET TRANSACTION READ ONLY")
            result = preflight_application(
                connection,
                root=PROJECT_ROOT,
                approved_manifest_path=APPROVED_MANIFEST,
                exclusion_path=EXCLUSION,
                generated_at=args.generated_at or now_utc(),
            )
            connection.rollback()
            _write_json(PREFLIGHT_JSON, result)
            PREFLIGHT_MD.parent.mkdir(parents=True, exist_ok=True)
            PREFLIGHT_MD.write_text(preflight_markdown(result), encoding="utf-8")
            print(
                json.dumps(
                    {
                        "status": result["status"],
                        "canonical_write_performed": False,
                        "preflight_json": str(PREFLIGHT_JSON.relative_to(PROJECT_ROOT)),
                        "preflight_report": str(PREFLIGHT_MD.relative_to(PROJECT_ROOT)),
                        "required_apply_confirmation_token": result[
                            "required_apply_confirmation_token"
                        ],
                    },
                    indent=2,
                    sort_keys=True,
                )
            )
            return 0 if result["status"] == "pass" else 1

        if args.command == "verify":
            connection.execute("SET TRANSACTION READ ONLY")
            result = verify_applied_manifest(
                connection,
                root=PROJECT_ROOT,
                approved_manifest_path=APPROVED_MANIFEST,
                exclusion_path=EXCLUSION,
                receipt_path=RECEIPT,
                generated_at=args.generated_at or now_utc(),
            )
            connection.rollback()
            _write_json(VERIFICATION_JSON, result)
            VERIFICATION_MD.parent.mkdir(parents=True, exist_ok=True)
            VERIFICATION_MD.write_text(
                post_ingest_verification_markdown(result), encoding="utf-8"
            )
            print(
                json.dumps(
                    {
                        "status": result["status"],
                        "canonical_write_performed": False,
                        "verification_json": str(
                            VERIFICATION_JSON.relative_to(PROJECT_ROOT)
                        ),
                        "verification_report": str(
                            VERIFICATION_MD.relative_to(PROJECT_ROOT)
                        ),
                        "verification_sha256": result["verification_sha256"],
                        "failures": result["failures"],
                        "mcp_deployment_performed": False,
                    },
                    indent=2,
                    sort_keys=True,
                )
            )
            return 0 if result["status"] == "pass" else 1

        if RECEIPT.exists():
            raise FileExistsError(f"Application receipt already exists: {RECEIPT}")
        receipt = apply_approved_manifest(
            connection,
            root=PROJECT_ROOT,
            approved_manifest_path=APPROVED_MANIFEST,
            exclusion_path=EXCLUSION,
            confirmation_token=args.confirmation_token,
            applied_at=args.applied_at or now_utc(),
        )
        _write_json(RECEIPT, receipt, immutable=True)
        print(json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2))
        return 0
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
