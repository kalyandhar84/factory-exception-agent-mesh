# A2A Agent Mesh Design

A2A is used as the collaboration model between specialized manufacturing agents. Each agent owns a domain and produces evidence that the supervisor agent can reason over.

## Agents

| Agent | Domain | Output |
| --- | --- | --- |
| Production Agent | MES, OEE, schedule, order progress | Production impact evidence card |
| Quality Agent | Defects, scrap, control limits, containment | Quality risk evidence card |
| Maintenance Agent | Alarms, anomalies, asset health | Maintenance evidence card |
| Supply Agent | Supplier lots, inventory, material readiness | Supply risk evidence card |
| Safety Agent | EHS observations and human risk | Safety evidence card |
| Supervisor Agent | Cross domain synthesis | Triage result and action plan |

## Message flow

1. Supervisor creates exception context.
2. Supervisor requests evidence from specialist agents.
3. Specialist agents query MCP tools or local event context.
4. Specialist agents return evidence cards.
5. Supervisor creates triage result.
6. Human leader approves or changes the action plan.

## Why this matters

Manufacturing exceptions often cross many domains. A scrap spike can be caused by process drift, material variation, maintenance degradation, operator handover, or a supplier lot issue. A2A helps keep those perspectives separate while still allowing collaboration.
