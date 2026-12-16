import tempfile
import unittest
from pathlib import Path

from power_map.db import initialize, transactional


class DatabaseRepositoryTests(unittest.TestCase):
    def test_repository_operation_rolls_back_completely(self):
        with tempfile.TemporaryDirectory() as directory:
            connection = initialize(
                Path(directory) / "repository.db",
                timestamp="2026-09-12T15:00:00Z",
            )

            @transactional
            def failing_operation(repository):
                repository.execute(
                    "INSERT INTO entity_type_vocabulary(entity_type, definition) VALUES (?, ?)",
                    ("rollback_sentinel", "This row must be rolled back"),
                )
                raise RuntimeError("sentinel failure")

            try:
                with self.assertRaisesRegex(RuntimeError, "sentinel failure"):
                    failing_operation(connection)
                self.assertIsNone(
                    connection.execute(
                        "SELECT entity_type FROM entity_type_vocabulary WHERE entity_type = ?",
                        ("rollback_sentinel",),
                    ).fetchone()
                )
            finally:
                connection.close()


if __name__ == "__main__":
    unittest.main()
