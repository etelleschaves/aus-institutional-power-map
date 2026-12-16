"""Manifest-driven extraction of reviewable records from official PDFs."""

from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from io import BytesIO
from typing import Any

from .base import AdapterError, AdapterResult, CandidateRecord


def _normal_text(value: str) -> str:
    return " ".join(value.split()).casefold()


class PolicyDocumentAdapter:
    name = "policy_document"
    version = "0.3.0"

    def parse(self, payload: bytes, *, package: dict[str, Any]) -> AdapterResult:
        if package.get("package_version") != "0.1.0":
            raise AdapterError(f"Unsupported policy package version {package.get('package_version')!r}")
        expected_hash = package.get("expected_sha256")
        actual_hash = hashlib.sha256(payload).hexdigest()
        if expected_hash != actual_hash:
            raise AdapterError(
                f"Policy document hash changed: expected {expected_hash}, found {actual_hash}"
            )
        records = package.get("records")
        if not isinstance(records, list) or not records:
            raise AdapterError("Policy package contains no record proposals")

        try:
            from pypdf import PdfReader
        except ImportError as exc:  # pragma: no cover - configuration failure
            raise RuntimeError(
                "Policy PDF extraction requires `pip install -e '.[policy]'`"
            ) from exc
        try:
            reader = PdfReader(BytesIO(payload))
        except Exception as exc:
            raise AdapterError(f"Cannot open policy PDF: {exc}") from exc

        page_cache: dict[int, str] = {}
        candidates: list[CandidateRecord] = []
        anchor_pages: set[int] = set()
        for index, proposal in enumerate(records, start=1):
            if proposal.get("proposed_record_type") not in {
                "entity",
                "event",
                "relationship",
                "claim",
            }:
                raise AdapterError(f"Policy proposal {index} has an unsupported record type")
            source_key = proposal.get("source_external_key")
            if not source_key:
                raise AdapterError(f"Policy proposal {index} has no source_external_key")
            singular_anchor = proposal.get("source_anchor")
            plural_anchors = proposal.get("source_anchors")
            if singular_anchor is not None and plural_anchors is not None:
                raise AdapterError(
                    f"Policy proposal {source_key} cannot declare both source_anchor and source_anchors"
                )
            if plural_anchors is not None:
                if not isinstance(plural_anchors, list) or not plural_anchors:
                    raise AdapterError(
                        f"Policy proposal {source_key} must declare at least one source anchor"
                    )
                anchors = plural_anchors
            else:
                anchors = [singular_anchor or {}]

            parsed_anchors: list[dict[str, Any]] = []
            for anchor_index, anchor in enumerate(anchors, start=1):
                if not isinstance(anchor, dict):
                    raise AdapterError(
                        f"Policy proposal {source_key} anchor {anchor_index} is not an object"
                    )
                page_number = anchor.get("pdf_page")
                if not isinstance(page_number, int) or not (
                    1 <= page_number <= len(reader.pages)
                ):
                    raise AdapterError(
                        f"Policy proposal {source_key} anchor {anchor_index} has an invalid PDF page"
                    )
                if page_number not in page_cache:
                    page_cache[page_number] = (
                        reader.pages[page_number - 1].extract_text() or ""
                    )
                page_text = page_cache[page_number]
                normalized_page = _normal_text(page_text)
                missing_terms = [
                    str(term)
                    for term in anchor.get("required_terms", [])
                    if _normal_text(str(term)) not in normalized_page
                ]
                if missing_terms:
                    raise AdapterError(
                        f"Policy proposal {source_key} anchor {anchor_index} is missing "
                        "required page terms: " + ", ".join(missing_terms)
                    )
                parsed_anchors.append(
                    {
                        "anchor_type": "page",
                        "locator": anchor.get("locator") or f"PDF page {page_number}",
                        "paraphrase": anchor.get("paraphrase")
                        or (
                            "The official document supports the proposed "
                            f"{proposal['proposed_record_type']} record."
                        ),
                        "extracted_text": page_text.strip(),
                    }
                )
                anchor_pages.add(page_number)

            payload_copy = deepcopy(proposal.get("payload") or {})
            payload_copy.pop("source_anchor", None)
            payload_copy.pop("source_anchors", None)
            if plural_anchors is None:
                payload_copy["source_anchor"] = parsed_anchors[0]
            else:
                payload_copy["source_anchors"] = parsed_anchors
            candidates.append(
                CandidateRecord(
                    source_external_key=source_key,
                    proposed_record_type=proposal["proposed_record_type"],
                    payload=payload_copy,
                )
            )

        metadata = reader.metadata or {}
        return AdapterResult(
            source_metadata={
                "scope_id": package["package_id"],
                "package_id": package["package_id"],
                "published_at": package.get("published_at"),
                "page_count": len(reader.pages),
                "anchored_pages": sorted(anchor_pages),
                "record_count": len(candidates),
                "document_title": metadata.get("/Title") or package.get("title"),
                "expected_sha256": expected_hash,
            },
            records=candidates,
        )


def load_policy_package(path: Any) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))
