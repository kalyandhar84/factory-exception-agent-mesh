from __future__ import annotations

from typing import Any, Dict


def supervisor_prompt(triage: Dict[str, Any]) -> str:
    """Create a model prompt for Azure OpenAI or OpenAI based supervisor review."""
    actions = "\n".join(f"{idx + 1}. {action}" for idx, action in enumerate(triage.get("recommended_actions", [])))
    evidence = "\n".join(
        f"- {card.get('agent_id')}: {card.get('severity')} confidence {card.get('confidence')} summary {card.get('summary')}"
        for card in triage.get("evidence_cards", [])
    )
    return f"""You are a manufacturing exception supervisor agent.

Goal:
Review the evidence and produce a clear action plan for a human manufacturing leader.

Rules:
1. Do not recommend unsafe restart without human approval.
2. Cite evidence cards by agent id.
3. Separate containment, investigation, recovery, and communication actions.
4. Identify open questions and owners.
5. Keep the tone practical and concise.

Triage summary:
{triage.get('summary')}

Severity:
{triage.get('severity')}

Evidence:
{evidence}

Recommended actions drafted by rule engine:
{actions}
"""


def azure_foundry_architecture_note() -> Dict[str, Any]:
    return {
        "pattern": "Azure AI Foundry plus MCP tools plus A2A agent mesh",
        "components": [
            "Azure AI Foundry project for prompt assets, evaluations, model deployment, and governance",
            "Azure OpenAI or model catalog deployment for supervisor and specialist agents",
            "MCP tool servers for MES, QMS, CMMS, ERP, historian, and document stores",
            "Vector index for SOPs, control plans, FMEAs, manuals, and lessons learned",
            "Event Hub or Fabric Real Time Intelligence for event ingestion",
            "Application Insights or OpenTelemetry for tracing and audit",
            "Entra ID for identity and role based access",
        ],
        "guardrails": [
            "Start with read only tools",
            "Use approval gates for write actions",
            "Log every tool call, prompt, model output, and human decision",
            "Keep OT control out of direct agent reach unless validated by industrial safety governance",
        ],
    }
