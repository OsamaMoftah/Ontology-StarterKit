"""Give a command-line agent the same two calls the MCP server offers."""

from __future__ import annotations

import json
from pathlib import Path
import sys

from ontology_starterkit.mcp_server import list_pack_tools, run_query_tool


def main() -> None:
    packs, command, *rest = sys.argv[1:]
    if command == "list_packs":
        result: object = list_pack_tools(Path(packs))
    else:
        pack, query, *pairs = rest
        result = run_query_tool(pack, query, inputs=dict(pair.split("=", 1) for pair in pairs), examples_root=Path(packs))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
