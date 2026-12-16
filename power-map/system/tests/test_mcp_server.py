import asyncio
import os
import sys
import tempfile
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from power_map.db import initialize
from power_map.mcp_server import build_server
from tests.test_queries import (
    ACTOR_A_ID,
    CLAIM_A_ONE,
    REFORM_ID,
    TIMESTAMP,
    seed_query_fixture,
)


class McpServerTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.directory.name) / "mcp.sqlite"
        connection = initialize(self.database_path, timestamp=TIMESTAMP)
        seed_query_fixture(connection)
        connection.close()

    def tearDown(self):
        self.directory.cleanup()

    def test_tool_contract_is_bounded_and_read_only(self):
        async def inspect_tools():
            tools = await build_server(database_target=self.database_path).list_tools()
            self.assertEqual(
                {tool.name for tool in tools},
                {
                    "search_entities",
                    "get_entity_profile",
                    "list_reforms",
                    "get_reform_components",
                    "get_actor_positions",
                    "compare_actor_positions",
                    "trace_claim_evidence",
                    "search_evidence",
                    "list_historical_product_outcomes",
                    "get_historical_product_outcome",
                },
            )
            for tool in tools:
                self.assertTrue(tool.annotations.readOnlyHint)
                self.assertFalse(tool.annotations.destructiveHint)
                self.assertFalse(tool.annotations.openWorldHint)
                self.assertEqual(tool.outputSchema["type"], "object")

        asyncio.run(inspect_tools())

    def test_stdio_protocol_lists_and_calls_tools(self):
        async def exercise_protocol():
            parameters = StdioServerParameters(
                command=sys.executable,
                args=["-m", "power_map.mcp_server"],
                cwd=Path(__file__).resolve().parents[1],
                env={
                    **os.environ,
                    "POWER_MAP_DB": str(self.database_path),
                    "PYTHONDONTWRITEBYTECODE": "1",
                },
            )
            async with stdio_client(parameters) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    initialized = await session.initialize()
                    self.assertEqual(initialized.serverInfo.name, "maw-aus-power-map")
                    tools = (await session.list_tools()).tools
                    self.assertEqual(len(tools), 10)

                    reforms = await session.call_tool("list_reforms", {})
                    self.assertFalse(reforms.isError)
                    self.assertEqual(reforms.structuredContent["count"], 1)
                    self.assertEqual(
                        reforms.structuredContent["reforms"][0]["entity_id"], REFORM_ID
                    )

                    profile = await session.call_tool(
                        "get_entity_profile",
                        {"entity_id": ACTOR_A_ID, "as_of": "2026-05-01"},
                    )
                    self.assertFalse(profile.isError)
                    self.assertEqual(profile.structuredContent["counts"]["relationships"], 1)

                    evidence = await session.call_tool(
                        "trace_claim_evidence",
                        {"claim_id": CLAIM_A_ONE},
                    )
                    self.assertFalse(evidence.isError)
                    self.assertEqual(evidence.structuredContent["evidence_count"], 1)
                    self.assertEqual(
                        evidence.structuredContent["evidence"][0]["locator"], "page 4"
                    )

        asyncio.run(exercise_protocol())


if __name__ == "__main__":
    unittest.main()
