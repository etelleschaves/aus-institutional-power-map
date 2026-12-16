"""Parser for Treasury consultation landing pages."""

from __future__ import annotations

import re
from datetime import datetime
from html.parser import HTMLParser
from urllib.parse import urlparse

from .base import AdapterError, AdapterResult, CandidateRecord
from ..ids import derived_event_id


DATE_PATTERN = re.compile(r"\b(\d{1,2}\s+[A-Z][a-z]+\s+\d{4})\b")


class _BlockParser(HTMLParser):
    block_tags = {"h1", "h2", "h3", "p", "li", "dt", "dd"}

    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.buffer: list[str] = []
        self.blocks: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.block_tags:
            if self.stack:
                self.stack.append(tag)
            else:
                self.stack = [tag]
                self.buffer = []

    def handle_data(self, data: str) -> None:
        if self.stack:
            self.buffer.append(data)

    def handle_endtag(self, tag: str) -> None:
        if not self.stack or tag not in self.block_tags:
            return
        if tag in self.stack:
            while self.stack:
                current = self.stack.pop()
                if current == tag:
                    break
        if not self.stack:
            text = " ".join("".join(self.buffer).split())
            if text:
                self.blocks.append((tag, text))
            self.buffer = []


def _iso_date(value: str) -> str:
    return datetime.strptime(value, "%d %B %Y").date().isoformat()


class TreasuryConsultationAdapter:
    name = "treasury_consultation"
    version = "0.1.0"
    catalog_source_id = "src-performance-test-consultation-2026"

    @staticmethod
    def consultation_id(url: str) -> str:
        match = re.search(r"/(c\d{4}-\d+)(?:/|$)", urlparse(url).path)
        if not match:
            raise AdapterError(f"Cannot derive Treasury consultation ID from {url}")
        return match.group(1)

    @staticmethod
    def _dates(blocks: list[tuple[str, str]]) -> tuple[str, str]:
        opened: str | None = None
        closed: str | None = None
        flattened = [text for _, text in blocks]
        for index, (tag, text) in enumerate(blocks):
            lowered = text.casefold()
            if tag != "dt" or lowered not in {"opened", "closed"}:
                continue
            nearby = " ".join(value for _, value in blocks[index + 1 : index + 4])
            match = DATE_PATTERN.search(nearby)
            if match and lowered == "opened" and not opened:
                opened = _iso_date(match.group(1))
            if match and lowered == "closed" and not closed:
                closed = _iso_date(match.group(1))

        if not opened or not closed:
            whole = " ".join(flattened)
            dates = DATE_PATTERN.findall(whole)
            if len(dates) >= 2:
                opened = opened or _iso_date(dates[0])
                closed = closed or _iso_date(dates[-1])
        if not opened or not closed:
            raise AdapterError("Could not identify Treasury consultation open and close dates")
        return opened, closed

    @staticmethod
    def _options(blocks: list[tuple[str, str]]) -> list[str]:
        options: list[str] = []
        in_options = False
        for tag, text in blocks:
            if tag in {"h1", "h2", "h3"}:
                if text.casefold() == "what we are considering":
                    in_options = True
                    continue
                if in_options:
                    break
            if in_options and tag == "li":
                options.append(text.rstrip("."))
        return options

    def parse(self, payload: bytes, *, canonical_url: str) -> AdapterResult:
        decoded = payload.decode("utf-8")
        parser = _BlockParser()
        parser.feed(decoded)
        title = next((text for tag, text in parser.blocks if tag == "h1"), None)
        if not title:
            if 'id="app"' in decoded and "enable JavaScript" in decoded:
                raise AdapterError(
                    "Treasury returned its JavaScript application shell; "
                    "capture the rendered consultation DOM before parsing"
                )
            raise AdapterError("Treasury consultation page has no H1 title")
        consultation_id = self.consultation_id(canonical_url)
        opened, closed = self._dates(parser.blocks)
        options = self._options(parser.blocks)
        if not options:
            raise AdapterError("Treasury consultation page has no parsed options")

        reform_payload = {
            "entity_type": "reform",
            "entity_subtypes": [],
            "canonical_name": f"{title} — 2026 process",
            "aliases": [],
            "external_ids": [
                {
                    "system": "treasury_consultation_id",
                    "value": consultation_id,
                    "valid_from": opened,
                    "valid_to": None,
                }
            ],
            "jurisdictions": ["AU-COMMONWEALTH"],
            "tags": ["REG", "CAP", "CONS"],
            "status": "proposed",
            "valid_from": opened,
            "valid_to": None,
            "attributes": {"consultation_opened": opened, "consultation_closed": closed, "options": options},
            "source_locator": "Consultation summary and timeline",
        }

        records = [
            CandidateRecord(
                source_external_key=f"consultation:{consultation_id}",
                proposed_record_type="entity",
                payload=reform_payload,
            )
        ]
        for event_type, event_date, status in (
            ("consultation_opened", opened, "consulting"),
            ("consultation_closed", closed, "proposed"),
        ):
            external_key = f"{consultation_id}:{event_type}:{event_date}"
            records.append(
                CandidateRecord(
                    source_external_key=external_key,
                    proposed_record_type="event",
                    payload={
                        "event_id": derived_event_id("treasury_consultation", external_key),
                        "event_type": event_type,
                        "name": f"{title}: {event_type.replace('_', ' ')}",
                        "description": None,
                        "event_date": event_date,
                        "event_end_date": None,
                        "date_precision": "day",
                        "decision_stage": "consultation",
                        "participant_external_ids": [
                            {"system": "treasury_consultation_id", "value": consultation_id, "role": "reform_under_consultation"}
                        ],
                        "jurisdictions": ["AU-COMMONWEALTH"],
                        "outcome_status": status,
                        "source_locator": "Timeline",
                    },
                )
            )

        return AdapterResult(
            source_metadata={
                "consultation_id": consultation_id,
                "title": title,
                "opened": opened,
                "closed": closed,
                "option_count": len(options),
            },
            records=records,
        )
