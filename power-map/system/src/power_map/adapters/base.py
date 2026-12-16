"""Shared adapter result types."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class AdapterError(ValueError):
    """Raised when a source does not satisfy an adapter's declared contract."""


@dataclass(frozen=True)
class CandidateRecord:
    source_external_key: str
    proposed_record_type: str
    payload: dict[str, Any]


@dataclass(frozen=True)
class AdapterResult:
    source_metadata: dict[str, Any]
    records: list[CandidateRecord] = field(default_factory=list)

