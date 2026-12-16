import tempfile
import unittest
from pathlib import Path

from power_map.snapshot import capture_bytes


class SnapshotTests(unittest.TestCase):
    def test_snapshot_is_content_addressed_and_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            kwargs = {
                "data_root": root,
                "catalog_source_id": "src-test-source",
                "canonical_url": "https://example.gov.au/source",
                "retrieved_at": "2026-09-10T15:00:00Z",
                "content_type": "application/xml",
                "adapter_name": "test_adapter",
                "adapter_version": "0.1.0",
                "metadata": {"extract_date": "2026-09-07"},
            }
            first = capture_bytes(b"<root />", **kwargs)
            second = capture_bytes(b"<root />", **kwargs)
            self.assertEqual(first, second)
            self.assertEqual(len(list((root / "raw").rglob("*.xml"))), 1)
            self.assertEqual(len(list((root / "manifests").glob("*.json"))), 1)

    def test_existing_snapshot_can_be_reprocessed_by_a_new_adapter_version(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            kwargs = {
                "data_root": root,
                "catalog_source_id": "src-test-source",
                "canonical_url": "https://example.gov.au/source",
                "retrieved_at": "2026-09-10T15:00:00Z",
                "content_type": "application/xml",
                "adapter_name": "test_adapter",
                "adapter_version": "0.1.0",
                "metadata": {"scope_id": "test-scope", "anchored_pages": [1]},
            }
            first = capture_bytes(b"<root />", **kwargs)
            replay = capture_bytes(
                b"<root />",
                **{
                    **kwargs,
                    "retrieved_at": "2026-10-01T00:00:00Z",
                    "adapter_version": "0.2.0",
                    "metadata": {"scope_id": "test-scope", "anchored_pages": [1, 2]},
                },
            )
            self.assertEqual(replay, first)
            self.assertEqual(len(list((root / "raw").rglob("*.xml"))), 1)
            self.assertEqual(len(list((root / "manifests").glob("*.json"))), 1)


if __name__ == "__main__":
    unittest.main()
