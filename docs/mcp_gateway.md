# MCP Gateway Design

The MCP gateway is the boundary between AI agents and enterprise or plant systems. In this starter kit it is implemented locally so the project works without external systems.

## Tool catalog

* `get_line_status`
* `get_recent_alarms`
* `get_quality_defects`
* `get_supplier_lot_history`
* `get_exception_context`
* `find_related_events`

## Production mapping

| Tool | Production source | Notes |
| --- | --- | --- |
| `get_line_status` | MES or production historian | Read only order status, OEE, downtime, and line state |
| `get_recent_alarms` | CMMS, SCADA, historian | Read only alarm and asset health context |
| `get_quality_defects` | QMS, SPC, inspection system | Read only defect and inspection records |
| `get_supplier_lot_history` | ERP, supplier quality, traceability | Read only lot genealogy and supplier signals |
| `get_exception_context` | Event lakehouse | Summary context for prompting and routing |
| `find_related_events` | Event lakehouse or search index | Cross domain investigation support |

## Guardrails

Keep write tools separate from read tools. A write tool that creates a work order, blocks inventory, or opens a CAPA should require human approval and audit logging.
