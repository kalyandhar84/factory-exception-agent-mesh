from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict

from .data_store import EventStore
from .simulator import simulate_events
from .tools import FactoryMCPTools, tool_catalog


def _response(request_id: Any, result: Any = None, error: str | None = None) -> str:
    payload: Dict[str, Any] = {"jsonrpc": "2.0", "id": request_id}
    if error is not None:
        payload["error"] = {"message": error}
    else:
        payload["result"] = result
    return json.dumps(payload, sort_keys=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local MCP style JSON line server for Factory Exception Agent Mesh.")
    parser.add_argument("--events", default=None, help="Path to event JSONL file. If omitted, synthetic data is generated.")
    args = parser.parse_args(argv)

    if args.events:
        store = EventStore.from_jsonl(args.events)
    else:
        events, _ = simulate_events(count=180, seed=42)
        store = EventStore(events)
    tools = FactoryMCPTools(store)

    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            request = json.loads(raw)
            method = request.get("method")
            request_id = request.get("id")
            params = request.get("params", {})
            if method == "tools/list":
                print(_response(request_id, {"tools": tool_catalog()}), flush=True)
            elif method == "tools/call":
                name = params.get("name")
                arguments = params.get("arguments", {})
                print(_response(request_id, tools.call(name, arguments)), flush=True)
            elif method == "ping":
                print(_response(request_id, {"status": "ok"}), flush=True)
            else:
                print(_response(request_id, error=f"Unknown method: {method}"), flush=True)
        except Exception as exc:
            print(_response(None, error=str(exc)), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
