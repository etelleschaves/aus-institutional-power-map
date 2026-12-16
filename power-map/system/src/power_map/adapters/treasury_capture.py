"""Parser for a structured capture of the rendered Treasury consultation page."""

from __future__ import annotations

import json
from datetime import datetime

from .base import AdapterError, AdapterResult, CandidateRecord
from ..ids import derived_event_id


class TreasuryConsultationCaptureAdapter:
    name = "treasury_consultation_capture"
    version = "0.1.0"
    catalog_source_id = "src-performance-test-consultation-2026"
    canonical_url = "https://consult.treasury.gov.au/c2026-763205"
    scope_id = "treasury-consultation-page-2026"

    def parse(self, payload: bytes) -> AdapterResult:
        try:
            capture = json.loads(payload.decode("utf-8"))
        except Exception as exc:
            raise AdapterError(f"Cannot parse Treasury semantic capture: {exc}") from exc
        if capture.get("url") != self.canonical_url:
            raise AdapterError("Treasury capture URL does not match the declared consultation")
        if capture.get("h1") != "Strengthening the superannuation performance test":
            raise AdapterError("Treasury capture title changed")
        body = " ".join(str(capture.get("bodyText") or "").split())
        required = [
            "7 May 2026",
            "19 June 2026",
            "adjust benchmarks for emerging and alternative assets",
            "assess risk‑adjusted returns",
            "review the benchmarks on a regular basis",
            "extend the test to more superannuation products",
        ]
        missing = [term for term in required if term.casefold() not in body.casefold()]
        if missing:
            raise AdapterError("Treasury capture is missing: " + ", ".join(missing))

        consultation_id = "c2026-763205"
        opened = datetime.strptime("7 May 2026", "%d %B %Y").date().isoformat()
        closed = datetime.strptime("19 June 2026", "%d %B %Y").date().isoformat()
        treasury_id = {"system": "official_website", "value": "https://treasury.gov.au"}
        reform_id = {"system": "treasury_consultation_id", "value": consultation_id}
        common_anchor = {
            "anchor_type": "section",
            "locator": "Rendered page: Timeline and What we are considering",
            "paraphrase": "Treasury identifies the consultation dates and four categories of possible change.",
            "extracted_text": body,
        }
        records = [
            CandidateRecord(
                source_external_key="organisation:australian-treasury",
                proposed_record_type="entity",
                payload={
                    "entity_type": "organisation",
                    "entity_subtypes": ["department"],
                    "canonical_name": "Australian Treasury",
                    "aliases": [{"name": "Treasury", "alias_type": "common_name"}],
                    "external_ids": [treasury_id],
                    "jurisdictions": ["AU-COMMONWEALTH"],
                    "tags": ["EXEC", "FISC", "INFO"],
                    "status": "current",
                    "valid_from": None,
                    "valid_to": None,
                    "source_anchor": common_anchor,
                },
            ),
            CandidateRecord(
                source_external_key=f"consultation:{consultation_id}",
                proposed_record_type="entity",
                payload={
                    "entity_type": "reform",
                    "entity_subtypes": [],
                    "canonical_name": "Strengthening the Annual Superannuation Performance Test — 2026 process",
                    "aliases": [],
                    "external_ids": [reform_id],
                    "jurisdictions": ["AU-COMMONWEALTH"],
                    "tags": ["REG", "CAP", "CONS"],
                    "status": "proposed",
                    "valid_from": opened,
                    "valid_to": None,
                    "source_anchor": common_anchor,
                },
            ),
        ]
        for event_type, event_date, outcome, name in (
            (
                "consultation_opened",
                opened,
                "consulting",
                "Treasury opened consultation on strengthening the performance test",
            ),
            (
                "consultation_closed",
                closed,
                "proposed",
                "Treasury consultation on strengthening the performance test closed",
            ),
        ):
            key = f"{consultation_id}:{event_type}:{event_date}"
            records.append(
                CandidateRecord(
                    source_external_key=key,
                    proposed_record_type="event",
                    payload={
                        "event_id": derived_event_id("treasury_consultation", key),
                        "event_type": event_type,
                        "name": name,
                        "description": None,
                        "event_date": event_date,
                        "event_end_date": None,
                        "date_precision": "day",
                        "decision_stage": "consultation",
                        "participant_external_ids": [
                            {**treasury_id, "role": "consultation_owner"},
                            {**reform_id, "role": "reform_under_consultation"},
                        ],
                        "reform_external_ids": [reform_id],
                        "jurisdictions": ["AU-COMMONWEALTH"],
                        "outcome_status": outcome,
                        "confidence": "high",
                        "attributes": {
                            "consultation_id": consultation_id,
                            "final_policy_outcome_observed": False,
                        },
                        "source_anchor": common_anchor,
                    },
                )
            )
        return AdapterResult(
            source_metadata={
                "scope_id": self.scope_id,
                "consultation_id": consultation_id,
                "published_at": opened,
                "opened": opened,
                "closed": closed,
                "capture_method": capture.get("capture_method"),
                "captured_at": capture.get("captured_at"),
                "record_count": len(records),
            },
            records=records,
        )
