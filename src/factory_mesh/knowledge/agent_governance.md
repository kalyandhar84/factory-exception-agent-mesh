# Agent Governance Guide

Manufacturing AI agents must be governed differently from generic chatbots. They operate around safety, quality, cost, delivery, and compliance decisions. The recommended default is read only tools, evidence generation, and human approved actions.

Minimum controls:

* Role based access to tools
* Audit trail for prompts, tool calls, A2A messages, outputs, and approvals
* Clear distinction between read tools and write tools
* Guardrails for safety, quality release, equipment restart, supplier block, and schedule changes
* Versioned SOPs, control plans, and FMEA documents for RAG
* Evaluation sets for known exception scenarios

Agent outputs should show confidence, evidence references, and open questions. They should not hide uncertainty.
