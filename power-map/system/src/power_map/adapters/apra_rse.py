"""Parser for APRA's downloadable RSE Register XML or ZIP wrapper."""

from __future__ import annotations

from io import BytesIO
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from .base import AdapterError, AdapterResult, CandidateRecord


class ApraRseAdapter:
    name = "apra_rse_register"
    version = "0.1.0"
    scoped_version = "0.2.0"
    catalog_source_id = "src-apra-super-register"
    canonical_url = "https://www.apra.gov.au/registers/list-superannuation-institutions"

    @staticmethod
    def _xml_payload(payload: bytes) -> bytes:
        if not payload.startswith(b"PK"):
            return payload
        try:
            with ZipFile(BytesIO(payload)) as archive:
                names = sorted(name for name in archive.namelist() if name.lower().endswith(".xml"))
                if len(names) != 1:
                    raise AdapterError(f"Expected exactly one XML member in APRA ZIP, found {len(names)}")
                return archive.read(names[0])
        except BadZipFile as exc:
            raise AdapterError("APRA payload begins as ZIP but cannot be opened") from exc

    def parse(
        self,
        payload: bytes,
        *,
        registration_scope: set[str] | None = None,
        selection_scope_id: str | None = None,
    ) -> AdapterResult:
        try:
            root = ElementTree.fromstring(self._xml_payload(payload))
        except ElementTree.ParseError as exc:
            raise AdapterError(f"Invalid APRA XML: {exc}") from exc

        if root.tag != "SuperannuationDetails":
            raise AdapterError(f"Unexpected APRA root element: {root.tag}")

        extract_date = root.attrib.get("ExtractDate")
        declared_count = int(root.attrib.get("RecordCount", "-1"))
        rows = root.findall("Superannuation")
        if declared_count != len(rows):
            raise AdapterError(f"APRA RecordCount={declared_count}, parsed={len(rows)}")

        records: list[CandidateRecord] = []
        available_registrations: set[str] = set()
        for row in rows:
            name = (row.findtext("OrganisationName") or "").strip()
            registration = (row.findtext("RegNumber") or "").strip()
            abn = (row.attrib.get("ABN") or "").strip()
            sector_code = (row.findtext("SectorCode") or "").strip()
            if not name or not registration:
                raise AdapterError("APRA row is missing OrganisationName or RegNumber")
            available_registrations.add(registration)

            if registration_scope is not None and registration not in registration_scope:
                continue

            external_ids = [
                {"system": "apra_rse_registration", "value": registration, "valid_from": None, "valid_to": None}
            ]
            if abn:
                external_ids.append({"system": "abn", "value": abn, "valid_from": None, "valid_to": None})

            records.append(
                CandidateRecord(
                    source_external_key=f"rse:{registration}",
                    proposed_record_type="entity",
                    payload={
                        "entity_type": "organisation",
                        "entity_subtypes": ["superannuation_entity"],
                        "canonical_name": name,
                        "aliases": [],
                        "external_ids": external_ids,
                        "jurisdictions": ["AU-COMMONWEALTH"],
                        "tags": ["CAP", "REG"],
                        "status": "current",
                        "valid_from": None,
                        "valid_to": None,
                        "attributes": {"sector_code": sector_code, "extract_date": extract_date},
                        "source_locator": f"RegNumber={registration}",
                    },
                )
            )

        if registration_scope is not None:
            missing = sorted(registration_scope - available_registrations)
            if missing:
                raise AdapterError(
                    "APRA selection scope contains registrations absent from the XML: "
                    + ", ".join(missing)
                )

        metadata = {
            "extract_date": extract_date,
            "declared_record_count": declared_count,
            "parsed_record_count": len(rows),
        }
        if registration_scope is not None:
            metadata.update(
                {
                    "selection_scope_id": selection_scope_id,
                    "selection_rule": "RSE registration appears in the APRA MySuper Products worksheet",
                    "selected_record_count": len(records),
                    "excluded_record_count": len(rows) - len(records),
                }
            )
        return AdapterResult(source_metadata=metadata, records=records)
