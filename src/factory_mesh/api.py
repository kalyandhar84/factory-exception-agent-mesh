from __future__ import annotations

from typing import Optional

from .data_store import EventStore
from .mesh import AgentMesh
from .simulator import simulate_events
from .tools import FactoryMCPTools, tool_catalog


def create_app(events_path: Optional[str] = None):
    try:
        from fastapi import FastAPI, HTTPException
    except ImportError as exc:
        raise RuntimeError("Install the api extra with: pip install -e .[api]") from exc

    if events_path:
        store = EventStore.from_jsonl(events_path)
    else:
        events, _ = simulate_events(count=220, seed=42)
        store = EventStore(events)
    mesh = AgentMesh()
    tools = FactoryMCPTools(store)
    app = FastAPI(title="Factory Exception Agent Mesh API", version="0.1.0")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/metrics")
    def metrics():
        return store.metrics()

    @app.get("/triage")
    def triage(line_id: Optional[str] = None):
        return mesh.triage(store, line_id=line_id).to_dict()

    @app.get("/mcp/tools")
    def list_tools():
        return {"tools": tool_catalog()}

    @app.post("/mcp/tools/{tool_name}")
    def call_tool(tool_name: str, arguments: dict):
        try:
            return tools.call(tool_name, arguments)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    return app
