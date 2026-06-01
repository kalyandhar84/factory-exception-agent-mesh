# Data Model

The starter kit uses a simple event model so the agent pattern is easy to understand.

## Factory event

Required fields:

| Field | Purpose |
| --- | --- |
| `event_id` | Unique event id |
| `event_time` | Event timestamp |
| `event_type` | Domain event name |
| `site_id` | Plant or site |
| `line_id` | Production line |
| `source_system` | Source such as MES, QMS, CMMS, ERP, historian, or EHS |
| `payload` | Event specific data |

Optional context fields:

| Field | Purpose |
| --- | --- |
| `equipment_id` | Asset or station |
| `order_id` | Manufacturing order |
| `product_id` | Product family or SKU |
| `lot_id` | Material or supplier lot |
| `shift_id` | Shift context |
| `severity` | Info, low, medium, high, or critical |

## Triage result

The triage result includes exception type, severity, priority score, confidence, recommended actions, human approval flag, evidence cards, A2A messages, open questions, and governance notes.
