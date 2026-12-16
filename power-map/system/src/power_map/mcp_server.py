"""Read-only MCP server for the MAW-AUS canonical power-map store."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Any, Callable, Optional, Sequence

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from .db import DatabaseTarget, connect, normalize_json_value
from .evidence import search_evidence_anchors
from .queries import (
    READ_CONTROLS,
    compare_actor_positions as query_compare_actor_positions,
    get_actor_positions as query_actor_positions,
    get_entity_profile as query_entity_profile,
    get_historical_product_outcome as query_historical_product_outcome,
    get_reform_components as query_reform_components,
    list_historical_product_outcomes as query_historical_product_outcomes,
    list_reforms as query_list_reforms,
    search_entities as query_search_entities,
    trace_claim_evidence as query_claim_evidence,
)


SERVER_INSTRUCTIONS = """Read-only access to the verified MAW-AUS Australian institutional power map. Start with search_entities or list_reforms, use returned stable IDs in later calls, and trace consequential claims to primary-source anchors. The schema is domain-neutral: superannuation is one populated pilot, not the system boundary. Missing records are not evidence of absence. Similar positions, shared events, or relationships do not establish coordination, causation, or influence. Prefer bounded queries and preserve source locators when reporting findings."""

READ_ONLY = ToolAnnotations(
    readOnlyHint=True,
    destructiveHint=False,
    idempotentHint=True,
    openWorldHint=False,
)


def database_configuration() -> tuple[DatabaseTarget, Optional[str]]:
    """Read the same database environment contract used by the CLI."""
    database_url = os.environ.get("POWER_MAP_DATABASE_URL")
    sqlite_path = os.environ.get("POWER_MAP_DB")
    if database_url:
        target: DatabaseTarget = database_url
    elif sqlite_path:
        target = Path(sqlite_path)
    else:
        raise RuntimeError(
            "Set POWER_MAP_DATABASE_URL for PostgreSQL or POWER_MAP_DB for SQLite"
        )
    return target, os.environ.get("POWER_MAP_DATABASE_SCHEMA")


def build_server(
    *,
    database_target: Optional[DatabaseTarget] = None,
    schema: Optional[str] = None,
    host: str = "127.0.0.1",
    port: int = 8000,
) -> FastMCP:
    """Build the server; explicit database settings make protocol tests isolated."""
    if database_target is None:
        database_target, configured_schema = database_configuration()
        schema = schema or configured_schema

    server = FastMCP(
        "maw-aus-power-map",
        instructions=SERVER_INSTRUCTIONS,
        host=host,
        port=port,
        stateless_http=True,
        json_response=True,
    )

    def run_query(function: Callable[..., dict[str, Any]], *args: Any, **kwargs: Any) -> dict[str, Any]:
        connection = connect(database_target, schema=schema)
        try:
            return normalize_json_value(function(connection, *args, **kwargs))
        finally:
            connection.close()

    @server.tool(
        name="search_entities",
        title="Search canonical entities",
        description=(
            "Find verified entities across all policy domains by canonical name, alias, "
            "or external identifier. Returns stable entity IDs for follow-up tools."
        ),
        annotations=READ_ONLY,
        structured_output=True,
    )
    def search_entities(
        query: str,
        entity_type: Optional[str] = None,
        limit: int = 20,
    ) -> dict[str, Any]:
        return run_query(
            query_search_entities,
            query,
            entity_type=entity_type,
            limit=limit,
        )

    @server.tool(
        name="get_entity_profile",
        title="Get entity profile",
        description=(
            "Read a verified entity's identifiers, aliases, temporal relationships, "
            "event participation, and reform claims."
        ),
        annotations=READ_ONLY,
        structured_output=True,
    )
    def get_entity_profile(
        entity_id: str,
        as_of: Optional[str] = None,
        relationship_limit: int = 100,
        event_limit: int = 50,
        claim_limit: int = 100,
    ) -> dict[str, Any]:
        return run_query(
            query_entity_profile,
            entity_id,
            as_of=as_of,
            relationship_limit=relationship_limit,
            event_limit=event_limit,
            claim_limit=claim_limit,
        )

    @server.tool(
        name="list_reforms",
        title="List mapped reforms",
        description=(
            "List verified reforms that have a component taxonomy, optionally filtered "
            "by name, with component and claim counts."
        ),
        annotations=READ_ONLY,
        structured_output=True,
    )
    def list_reforms(query: Optional[str] = None, limit: int = 50) -> dict[str, Any]:
        return run_query(query_list_reforms, query=query, limit=limit)

    @server.tool(
        name="get_reform_components",
        title="Get reform components",
        description=(
            "Read the verified component taxonomy for a reform, including component "
            "source anchors and observed stance counts."
        ),
        annotations=READ_ONLY,
        structured_output=True,
    )
    def get_reform_components(reform_id: str) -> dict[str, Any]:
        return run_query(query_reform_components, reform_id)

    @server.tool(
        name="get_actor_positions",
        title="Get actor positions",
        description=(
            "Read verified, evidence-backed actor claims about a reform. Filter by actor, "
            "component, stance, or ISO as-of date."
        ),
        annotations=READ_ONLY,
        structured_output=True,
    )
    def get_actor_positions(
        reform_id: str,
        actor_id: Optional[str] = None,
        component_key: Optional[str] = None,
        stance: Optional[str] = None,
        as_of: Optional[str] = None,
        limit: int = 200,
    ) -> dict[str, Any]:
        return run_query(
            query_actor_positions,
            reform_id,
            actor_id=actor_id,
            component_key=component_key,
            stance=stance,
            as_of=as_of,
            limit=limit,
        )

    @server.tool(
        name="compare_actor_positions",
        title="Compare actor positions",
        description=(
            "Compare 2-20 selected actors across reform components. Classifications "
            "describe recorded stances only and never imply coordination or influence."
        ),
        annotations=READ_ONLY,
        structured_output=True,
    )
    def compare_actor_positions(
        reform_id: str,
        actor_ids: Sequence[str],
        component_keys: Optional[Sequence[str]] = None,
        as_of: Optional[str] = None,
    ) -> dict[str, Any]:
        return run_query(
            query_compare_actor_positions,
            reform_id,
            actor_ids,
            component_keys=component_keys,
            as_of=as_of,
        )

    @server.tool(
        name="trace_claim_evidence",
        title="Trace claim evidence",
        description=(
            "Trace a verified claim ID, or an explicitly requested superseded claim ID, "
            "to exact archived primary-source anchors and correction lineage."
        ),
        annotations=READ_ONLY,
        structured_output=True,
    )
    def trace_claim_evidence(
        claim_id: str,
        include_superseded: bool = False,
        include_extracted_text: bool = False,
        excerpt_chars: int = 600,
    ) -> dict[str, Any]:
        return run_query(
            query_claim_evidence,
            claim_id,
            include_superseded=include_superseded,
            include_extracted_text=include_extracted_text,
            excerpt_chars=excerpt_chars,
        )

    @server.tool(
        name="search_evidence",
        title="Search archived evidence",
        description=(
            "Search archived evidence-anchor locators, paraphrases, and extracted text "
            "across policy domains. Use returned source and anchor IDs for citation."
        ),
        annotations=READ_ONLY,
        structured_output=True,
    )
    def search_evidence(query: str, limit: int = 20) -> dict[str, Any]:
        def execute(connection, query_text, result_limit):
            results = search_evidence_anchors(connection, query_text, limit=result_limit)
            return {
                "query": query_text,
                "count": len(results),
                "results": results,
                "controls": READ_CONTROLS,
            }

        return run_query(execute, query, limit)

    @server.tool(
        name="list_historical_product_outcomes",
        title="List historical APRA product outcomes",
        description=(
            "List the verified 2021 APRA product-level performance-test outcomes. "
            "Filter by result, product type, mapping confidence, or presence in the "
            "current canonical snapshot. Absence never implies closure or succession."
        ),
        annotations=READ_ONLY,
        structured_output=True,
    )
    def list_historical_product_outcomes(
        result: Optional[str] = None,
        current_presence: Optional[str] = None,
        product_type: Optional[str] = None,
        match_confidence: Optional[str] = None,
        limit: int = 200,
    ) -> dict[str, Any]:
        return run_query(
            query_historical_product_outcomes,
            result=result,
            current_presence=current_presence,
            product_type=product_type,
            match_confidence=match_confidence,
            limit=limit,
        )

    @server.tool(
        name="get_historical_product_outcome",
        title="Get one historical APRA product outcome",
        description=(
            "Read one verified 2021 APRA product outcome and its exact result and "
            "identity evidence by canonical product ID, Product Unique Identifier, "
            "or event ID. Provide exactly one identifier."
        ),
        annotations=READ_ONLY,
        structured_output=True,
    )
    def get_historical_product_outcome(
        product_id: Optional[str] = None,
        product_unique_identifier: Optional[str] = None,
        event_id: Optional[str] = None,
    ) -> dict[str, Any]:
        return run_query(
            query_historical_product_outcome,
            product_id=product_id,
            product_unique_identifier=product_unique_identifier,
            event_id=event_id,
        )

    return server


def argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="power-map-mcp",
        description="Read-only MCP server for the MAW-AUS institutional power map",
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="STDIO for local clients; loopback streamable HTTP for local development",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Loopback port for streamable HTTP (default: 8000)",
    )
    return parser


def main() -> None:
    args = argument_parser().parse_args()
    if args.port < 1 or args.port > 65535:
        raise SystemExit("--port must be between 1 and 65535")
    server = build_server(host="127.0.0.1", port=args.port)
    server.run(transport=args.transport)


if __name__ == "__main__":
    main()
