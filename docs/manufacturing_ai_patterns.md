# Manufacturing AI Patterns

Factory Exception Agent Mesh focuses on high value manufacturing AI patterns that cross system boundaries.

## Patterns

| Pattern | Description |
| --- | --- |
| Exception command center | Agents collect evidence and draft an action plan for a production exception |
| Quality containment copilot | Defect and lot evidence is summarized for hold, release, or rework decisions |
| Maintenance correlation agent | Asset alarms and historian signals are correlated with quality and throughput impact |
| Supplier lot risk agent | ERP and QMS evidence is used to trace suspect material |
| Shift handover intelligence | Shift notes are connected to events and open issues |
| Human approved action workflow | Agents prepare actions but people approve operational decisions |

## Implementation guidance

Start with local synthetic data. Then connect to one read only source. Prove that the agent output is useful and auditable before adding more sources or write back capabilities.
