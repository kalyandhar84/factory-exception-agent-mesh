# Architecture

Factory Exception Agent Mesh is a reference architecture for manufacturing exception management. It shows how specialized agents can work together while using MCP style tools for controlled access to plant and enterprise context.

## Architecture goals

* Create a repeatable pattern for production, quality, maintenance, supply, safety, and supervisor agents.
* Keep enterprise system access behind explicit tool contracts.
* Make every agent output explainable with facts, confidence, source event ids, and recommendations.
* Keep human approval in the loop for containment, restart, release, supplier block, and schedule recovery.
* Provide a local first demo that can later be mapped to Azure AI Foundry, Azure OpenAI, OpenAI Agents SDK, or other agent runtimes.

## Logical layers

```text
Users and Interfaces
  Supervisor Console
  Engineer Workbench
  Operator View
  Executive Brief

Agent Mesh
  Supervisor Agent
  Production Agent
  Quality Agent
  Maintenance Agent
  Supply Agent
  Safety Agent

MCP Tool Gateway
  get_line_status
  get_quality_defects
  get_recent_alarms
  get_supplier_lot_history
  get_exception_context
  find_related_events

Enterprise Systems
  MES
  QMS
  CMMS
  ERP
  Historian
  SOP and engineering documents

Trust Layer
  Human approval
  RBAC
  Audit trail
  RAG document governance
  OT safety boundary
```

## A2A collaboration pattern

The supervisor agent requests evidence from each specialist agent. Each specialist returns an evidence card. The evidence card includes severity, confidence, facts, recommendations, and source event ids. The supervisor agent then produces a triage result with exception type, priority, recommended actions, open questions, and governance notes.

The reference implementation records every request and response as an A2A style message. This is not a full protocol implementation. It is a starter contract that can be adapted to official A2A agent cards and message flows.

## MCP tool pattern

MCP is represented by local tool contracts in `src/factory_mesh/tools.py`. Each tool has a name, description, input schema, and deterministic function implementation. A production implementation can wrap these functions with an official MCP SDK and connect them to real MES, QMS, CMMS, ERP, historian, or document systems.

Recommended production sequence:

1. Start with read only tools.
2. Add identity and role based authorization.
3. Log all tool calls and results.
4. Add approval gated write tools only after governance review.
5. Keep direct equipment control outside of the agent boundary unless validated by plant safety governance.

## Architecture page

Generate the visual architecture page with:

```powershell
factorymesh architecture --output reports\architecture.html
```

The dashboard command also generates `reports\architecture.html` next to the main dashboard.
