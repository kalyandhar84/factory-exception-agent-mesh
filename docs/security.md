# Security

This reference implementation runs locally and uses synthetic data. Production use requires enterprise security controls.

## Recommended controls

* Identity with role based access.
* Network segmentation between IT and OT systems.
* Read only MCP tools by default.
* Approval gated write tools.
* Secrets in a managed vault.
* Audit logs for every tool call.
* Prompt and response retention policy.
* Redaction for sensitive operator, customer, supplier, and product data.
* Threat modeling for tool injection and prompt injection.

## OT boundary

Do not allow an AI agent to directly control PLCs, robots, safety systems, or machine states without formal safety engineering, validation, and plant governance.
