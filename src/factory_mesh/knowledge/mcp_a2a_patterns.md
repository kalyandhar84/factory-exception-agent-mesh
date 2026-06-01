# MCP and A2A Patterns

MCP is best used as the tool and context boundary. It exposes system capabilities such as reading line status, looking up quality defects, retrieving alarm history, finding supplier lot evidence, and searching related events.

A2A is best used for collaboration between specialized agents. Production, Quality, Maintenance, Supply, Safety, and Supervisor agents can exchange evidence cards, request clarification, and hand off tasks without collapsing all logic into one agent.

Recommended pattern:

1. Supervisor Agent opens an exception context.
2. Specialist agents request MCP tool data.
3. Specialist agents return evidence cards.
4. Supervisor Agent synthesizes severity, priority, recommended actions, and approval gates.
5. Human leader approves, modifies, or rejects operational actions.
