# Governance

Manufacturing agents should be treated as operational decision support. The default pattern is evidence first and human approval before operational action.

## Recommended governance controls

* Define which tools are read only and which tools can write.
* Require approval before creating work orders, blocking lots, changing schedules, releasing product, or restarting equipment.
* Keep a complete audit trail of prompts, tool calls, A2A messages, model outputs, and approvals.
* Version prompts and knowledge documents.
* Test the workflow against known exception scenarios.
* Separate plant floor control from agent recommendations.

## Risk tiers

| Tier | Example | Control |
| --- | --- | --- |
| Low | Summarize events | Automated allowed |
| Medium | Recommend sampling increase | Human review recommended |
| High | Hold product or dispatch maintenance | Human approval required |
| Critical | Stop work or restart equipment | Site procedure and authorized human decision required |
