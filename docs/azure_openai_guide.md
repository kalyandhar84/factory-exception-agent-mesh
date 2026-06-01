# Azure AI and OpenAI Guide

This project is model agnostic. The local workflow uses deterministic agents so it can run anywhere. The same pattern can be connected to Azure AI Foundry, Azure OpenAI, OpenAI Agents SDK, or another enterprise agent runtime.

## Azure AI Foundry mapping

* Use a Foundry project for model deployment, prompt assets, evaluation, and governance.
* Use Azure OpenAI or Foundry model catalog for supervisor and specialist agents.
* Host MCP servers for MES, QMS, CMMS, ERP, historian, and document systems.
* Use Azure AI Search for RAG over SOPs, control plans, FMEAs, and engineering documents.
* Use Entra ID for identity and role based access.
* Use Application Insights or OpenTelemetry for tracing and audit.

## OpenAI Agents SDK mapping

* Model the Supervisor Agent as the top level orchestration agent.
* Model Production, Quality, Maintenance, Supply, and Safety as specialized handoff agents.
* Expose MCP tools or function tools for system access.
* Add guardrails for unsafe restart, product release, material block, and write back actions.
* Record traces and evaluation outputs.

## Prompt generation

The CLI can generate a supervisor prompt from a triage result:

```powershell
factorymesh prompt reports\triage_report.json --output reports\supervisor_prompt.md
```
