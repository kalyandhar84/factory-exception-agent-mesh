from __future__ import annotations

from typing import Any, Dict, List

from .data_store import EventStore


def tool_catalog() -> List[Dict[str, Any]]:
    return [
        {
            "name": "get_line_status",
            "description": "Return recent MES line status and production KPI events for a line.",
            "input_schema": {"type": "object", "properties": {"line_id": {"type": "string"}}, "required": ["line_id"]},
        },
        {
            "name": "get_recent_alarms",
            "description": "Return recent maintenance alarms for a line or equipment asset.",
            "input_schema": {"type": "object", "properties": {"line_id": {"type": "string"}, "equipment_id": {"type": "string"}}},
        },
        {
            "name": "get_quality_defects",
            "description": "Return quality defect records for a line or lot.",
            "input_schema": {"type": "object", "properties": {"line_id": {"type": "string"}, "lot_id": {"type": "string"}}},
        },
        {
            "name": "get_supplier_lot_history",
            "description": "Return supplier lot risk and traceability evidence for a lot.",
            "input_schema": {"type": "object", "properties": {"lot_id": {"type": "string"}}, "required": ["lot_id"]},
        },
        {
            "name": "get_exception_context",
            "description": "Summarize event counts, severity distribution, and line focus for an event store.",
            "input_schema": {"type": "object", "properties": {"line_id": {"type": "string"}}},
        },
        {
            "name": "find_related_events",
            "description": "Find events by line, event type, severity, lot, order, or equipment.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "line_id": {"type": "string"},
                    "event_type": {"type": "string"},
                    "severity": {"type": "string"},
                    "lot_id": {"type": "string"},
                    "order_id": {"type": "string"},
                    "equipment_id": {"type": "string"},
                    "limit": {"type": "integer"},
                },
            },
        },
    ]


class FactoryMCPTools:
    """Local MCP style tools over an EventStore.

    The methods intentionally avoid direct LLM dependencies. A real MCP server can
    wrap these functions with the official SDK while keeping the tool contracts.
    """

    def __init__(self, store: EventStore):
        self.store = store

    def call(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if name == "get_line_status":
            return self.get_line_status(arguments["line_id"])
        if name == "get_recent_alarms":
            return self.get_recent_alarms(arguments.get("line_id"), arguments.get("equipment_id"))
        if name == "get_quality_defects":
            return self.get_quality_defects(arguments.get("line_id"), arguments.get("lot_id"))
        if name == "get_supplier_lot_history":
            return self.get_supplier_lot_history(arguments["lot_id"])
        if name == "get_exception_context":
            return self.get_exception_context(arguments.get("line_id"))
        if name == "find_related_events":
            return self.find_related_events(**arguments)
        raise KeyError(f"Unknown tool: {name}")

    def get_line_status(self, line_id: str) -> Dict[str, Any]:
        events = [
            event for event in self.store.filter(line_id=line_id)
            if event.get("event_type") in {"production.line.status", "production.kpi.snapshot"}
        ]
        return {"line_id": line_id, "events": events[-25:], "count": len(events)}

    def get_recent_alarms(self, line_id: str | None = None, equipment_id: str | None = None) -> Dict[str, Any]:
        events = self.store.filter(line_id=line_id, equipment_id=equipment_id, event_type="maintenance.alarm.raised")
        return {"line_id": line_id, "equipment_id": equipment_id, "events": events[-25:], "count": len(events)}

    def get_quality_defects(self, line_id: str | None = None, lot_id: str | None = None) -> Dict[str, Any]:
        events = self.store.filter(line_id=line_id, lot_id=lot_id, event_type="quality.defect.detected")
        return {"line_id": line_id, "lot_id": lot_id, "events": events[-25:], "count": len(events)}

    def get_supplier_lot_history(self, lot_id: str) -> Dict[str, Any]:
        events = self.store.filter(lot_id=lot_id)
        risk = [event for event in events if event.get("event_type") == "supply.lot.risk"]
        return {"lot_id": lot_id, "event_count": len(events), "risk_event_count": len(risk), "events": events[-25:]}

    def get_exception_context(self, line_id: str | None = None) -> Dict[str, Any]:
        if line_id:
            subset = EventStore(self.store.filter(line_id=line_id))
            metrics = subset.metrics()
        else:
            metrics = self.store.metrics()
        return {"line_id": line_id, "metrics": metrics}

    def find_related_events(
        self,
        line_id: str | None = None,
        event_type: str | None = None,
        severity: str | None = None,
        lot_id: str | None = None,
        order_id: str | None = None,
        equipment_id: str | None = None,
        limit: int | None = 50,
    ) -> Dict[str, Any]:
        events = self.store.filter(
            line_id=line_id,
            event_type=event_type,
            severity=severity,
            lot_id=lot_id,
            order_id=order_id,
            equipment_id=equipment_id,
            limit=limit,
        )
        return {"events": events, "count": len(events)}
