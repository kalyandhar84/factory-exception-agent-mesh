from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Dict, List

from .data_store import EventStore


STYLE = """
:root { --bg: #0f172a; --panel: #111827; --card: #1f2937; --ink: #e5e7eb; --muted: #94a3b8; --accent: #38bdf8; --warn: #f59e0b; --bad: #ef4444; --good: #22c55e; }
body { margin: 0; font-family: Inter, Segoe UI, Arial, sans-serif; background: var(--bg); color: var(--ink); }
a { color: var(--accent); }
.hero { padding: 48px 56px 24px; background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #083344 100%); }
.hero h1 { margin: 0; font-size: 42px; line-height: 1.05; }
.hero p { max-width: 1040px; font-size: 18px; color: var(--muted); }
.wrap { padding: 24px 56px 56px; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; }
.card { background: var(--card); border: 1px solid #334155; border-radius: 16px; padding: 18px; box-shadow: 0 20px 36px rgba(0,0,0,.20); }
.card h3 { margin: 0 0 10px; }
.metric { font-size: 34px; font-weight: 800; color: var(--accent); }
.muted { color: var(--muted); }
.badge { display: inline-block; border-radius: 999px; padding: 4px 10px; margin: 2px; font-size: 12px; background: #334155; color: var(--ink); }
.badge.high, .badge.critical { background: rgba(239, 68, 68, .25); color: #fecaca; }
.badge.medium { background: rgba(245, 158, 11, .25); color: #fde68a; }
.badge.info, .badge.low { background: rgba(34, 197, 94, .18); color: #bbf7d0; }
.table { width: 100%; border-collapse: collapse; overflow: hidden; border-radius: 12px; }
.table th, .table td { padding: 10px 12px; border-bottom: 1px solid #334155; text-align: left; vertical-align: top; }
.table th { background: #020617; color: #bfdbfe; }
.timeline { border-left: 3px solid var(--accent); padding-left: 18px; }
.timeline-item { margin: 0 0 16px; }
.kbd { font-family: Consolas, monospace; background: #020617; padding: 2px 7px; border-radius: 6px; }
.layer { border: 1px solid #334155; border-radius: 18px; padding: 18px; margin-bottom: 18px; background: rgba(15,23,42,.72); }
.layer h2 { margin-top: 0; }
.node-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; }
.node { background: #1f2937; border: 1px solid #475569; border-radius: 14px; padding: 14px; min-height: 74px; }
.node strong { display: block; color: #f8fafc; }
.arrow { text-align: center; color: var(--accent); font-weight: 800; margin: 10px 0; }
.footer { padding: 24px 56px; color: var(--muted); border-top: 1px solid #334155; }
"""


def _esc(value: Any) -> str:
    return html.escape(str(value))


def render_dashboard(store: EventStore, triage: Dict[str, Any], output: str | Path) -> None:
    metrics = store.metrics()
    cards = triage.get("evidence_cards", [])
    messages = triage.get("a2a_messages", [])
    events = sorted(store.events, key=lambda event: event.get("event_time", ""))[-40:]
    card_html = "".join(_render_evidence_card(card) for card in cards)
    actions = "".join(f"<li>{_esc(action)}</li>" for action in triage.get("recommended_actions", []))
    event_rows = "".join(
        f"<tr><td>{_esc(event.get('event_time'))}</td><td>{_esc(event.get('line_id'))}</td><td>{_esc(event.get('event_type'))}</td><td><span class='badge {_esc(event.get('severity', 'info'))}'>{_esc(event.get('severity', 'info'))}</span></td><td>{_esc(event.get('source_system'))}</td></tr>"
        for event in events
    )
    message_rows = "".join(
        f"<tr><td>{_esc(msg.get('sender'))}</td><td>{_esc(msg.get('recipient'))}</td><td>{_esc(msg.get('intent'))}</td><td>{_esc(msg.get('content', {}).get('summary', msg.get('content', {}).get('question', '')))}</td></tr>"
        for msg in messages[-20:]
    )
    event_counts = "".join(f"<span class='badge'>{_esc(k)}: {_esc(v)}</span>" for k, v in metrics.get("event_type_counts", {}).items())
    severity_counts = "".join(f"<span class='badge {_esc(k)}'>{_esc(k)}: {_esc(v)}</span>" for k, v in metrics.get("severity_counts", {}).items())

    html_text = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Factory Exception Agent Mesh Dashboard</title>
<style>{STYLE}</style>
</head>
<body>
<section class="hero">
<h1>Factory Exception Agent Mesh</h1>
<p>Agentic manufacturing exception command center with production, quality, maintenance, supply, safety, and supervisor agents. This dashboard is generated from local synthetic events and an explainable triage result.</p>
<p><a href="architecture.html">Open Architecture Page</a></p>
</section>
<main class="wrap">
<section class="grid">
<div class="card"><h3>Exception Type</h3><div class="metric">{_esc(triage.get('exception_type'))}</div><p class="muted">{_esc(triage.get('summary'))}</p></div>
<div class="card"><h3>Severity</h3><div class="metric">{_esc(triage.get('severity'))}</div><p><span class="badge {_esc(triage.get('severity'))}">priority {_esc(triage.get('priority_score'))}</span></p></div>
<div class="card"><h3>Confidence</h3><div class="metric">{_esc(triage.get('confidence'))}</div><p class="muted">Human approval required: {_esc(triage.get('human_approval_required'))}</p></div>
<div class="card"><h3>Events</h3><div class="metric">{_esc(metrics.get('event_count'))}</div><p class="muted">Across {_esc(metrics.get('line_count'))} lines and {_esc(metrics.get('equipment_count'))} assets</p></div>
</section>
<section class="grid" style="margin-top:16px">
<div class="card"><h3>Event Type Mix</h3>{event_counts}</div>
<div class="card"><h3>Severity Mix</h3>{severity_counts}</div>
</section>
<section class="card" style="margin-top:16px">
<h2>Recommended Actions</h2>
<ol>{actions}</ol>
</section>
<section style="margin-top:16px">
<h2>Agent Evidence Cards</h2>
<div class="grid">{card_html}</div>
</section>
<section class="card" style="margin-top:16px">
<h2>A2A Message Trace</h2>
<table class="table"><thead><tr><th>Sender</th><th>Recipient</th><th>Intent</th><th>Summary</th></tr></thead><tbody>{message_rows}</tbody></table>
</section>
<section class="card" style="margin-top:16px">
<h2>Recent Event Timeline</h2>
<table class="table"><thead><tr><th>Time</th><th>Line</th><th>Event</th><th>Severity</th><th>Source</th></tr></thead><tbody>{event_rows}</tbody></table>
</section>
</main>
<footer class="footer">Generated locally by Factory Exception Agent Mesh. This is a reference implementation and not a certified MES, QMS, CMMS, EHS, or safety system.</footer>
</body>
</html>"""
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html_text, encoding="utf-8")


def _render_evidence_card(card: Dict[str, Any]) -> str:
    facts = "".join(f"<li>{_esc(fact)}</li>" for fact in card.get("facts", []))
    recs = "".join(f"<li>{_esc(rec)}</li>" for rec in card.get("recommendations", []))
    return f"""
<div class="card">
<h3>{_esc(card.get('title'))}</h3>
<p><span class="badge {_esc(card.get('severity'))}">{_esc(card.get('severity'))}</span><span class="badge">confidence {_esc(card.get('confidence'))}</span></p>
<p>{_esc(card.get('summary'))}</p>
<h4>Facts</h4><ul>{facts}</ul>
<h4>Recommendations</h4><ul>{recs}</ul>
</div>
"""


def render_architecture(output: str | Path) -> None:
    html_text = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Factory Exception Agent Mesh Architecture</title>
<style>{STYLE}</style>
</head>
<body>
<section class="hero">
<h1>Architecture Page</h1>
<p>Reference architecture for agentic manufacturing exception management using MCP for tools and context, A2A for agent collaboration, RAG for grounded knowledge, and human approval for operational control.</p>
</section>
<main class="wrap">
<div class="layer">
<h2>1. Experience Layer</h2>
<div class="node-grid">
<div class="node"><strong>Supervisor Console</strong><span class="muted">Exception timeline, evidence cards, approvals, next actions.</span></div>
<div class="node"><strong>Engineer Workbench</strong><span class="muted">Root cause analysis, signals, genealogy, and change history.</span></div>
<div class="node"><strong>Operator View</strong><span class="muted">Plain language alerts, checklists, and escalation notes.</span></div>
<div class="node"><strong>Executive Brief</strong><span class="muted">Business impact, risk, and action ownership.</span></div>
</div>
</div>
<div class="arrow">↓</div>
<div class="layer">
<h2>2. Agent Mesh Layer</h2>
<div class="node-grid">
<div class="node"><strong>Supervisor Agent</strong><span class="muted">Synthesizes evidence and enforces approval gates.</span></div>
<div class="node"><strong>Production Agent</strong><span class="muted">MES, throughput, OEE, orders, schedule risk.</span></div>
<div class="node"><strong>Quality Agent</strong><span class="muted">QMS, defects, containment, inspection evidence.</span></div>
<div class="node"><strong>Maintenance Agent</strong><span class="muted">CMMS, alarms, historian anomalies, asset health.</span></div>
<div class="node"><strong>Supply Agent</strong><span class="muted">ERP, lots, suppliers, inventory readiness.</span></div>
<div class="node"><strong>Safety Agent</strong><span class="muted">EHS observations and human risk signals.</span></div>
</div>
<p class="muted">A2A messages carry requests, responses, evidence cards, confidence, and handoff intent between specialized agents.</p>
</div>
<div class="arrow">↓</div>
<div class="layer">
<h2>3. MCP Tool Gateway</h2>
<div class="node-grid">
<div class="node"><strong>get_line_status</strong><span class="muted">MES line status and KPI context.</span></div>
<div class="node"><strong>get_quality_defects</strong><span class="muted">Defect records and lot focused quality data.</span></div>
<div class="node"><strong>get_recent_alarms</strong><span class="muted">Asset alarms and repeat counts.</span></div>
<div class="node"><strong>get_supplier_lot_history</strong><span class="muted">Material and supplier risk evidence.</span></div>
<div class="node"><strong>find_related_events</strong><span class="muted">Cross domain event search.</span></div>
<div class="node"><strong>get_exception_context</strong><span class="muted">Summary context for agent prompts.</span></div>
</div>
<p class="muted">The starter kit runs these tools locally. A production implementation can wrap the same contracts with official MCP SDK servers, identity, audit, and network controls.</p>
</div>
<div class="arrow">↓</div>
<div class="layer">
<h2>4. Enterprise System Layer</h2>
<div class="node-grid">
<div class="node"><strong>MES</strong><span class="muted">Orders, line status, OEE, downtime, yield.</span></div>
<div class="node"><strong>QMS</strong><span class="muted">Inspection results, defects, NCR, CAPA.</span></div>
<div class="node"><strong>CMMS</strong><span class="muted">Work orders, alarms, maintenance history.</span></div>
<div class="node"><strong>ERP</strong><span class="muted">Inventory, suppliers, purchase orders, costs.</span></div>
<div class="node"><strong>Historian</strong><span class="muted">Signals, tags, process windows, anomalies.</span></div>
<div class="node"><strong>Document Stores</strong><span class="muted">SOPs, control plans, FMEAs, manuals, policies.</span></div>
</div>
</div>
<div class="arrow">↓</div>
<div class="layer">
<h2>5. Trust, Governance, and Deployment</h2>
<div class="node-grid">
<div class="node"><strong>Human In The Loop</strong><span class="muted">Containment, restart, supplier block, and work order actions require approval.</span></div>
<div class="node"><strong>RBAC and Identity</strong><span class="muted">Separate read tools from write tools and restrict by role.</span></div>
<div class="node"><strong>Audit Trail</strong><span class="muted">Store prompts, tool calls, A2A messages, evidence, and approvals.</span></div>
<div class="node"><strong>RAG Governance</strong><span class="muted">Version SOPs, control plans, FMEAs, and policy documents.</span></div>
<div class="node"><strong>Azure AI and OpenAI</strong><span class="muted">Use models, tools, evals, guardrails, and traceability where appropriate.</span></div>
<div class="node"><strong>OT Safety Boundary</strong><span class="muted">No direct PLC control in this reference implementation.</span></div>
</div>
</div>
<section class="card">
<h2>Recommended Production Pattern</h2>
<p>Start with read only MCP tools, evidence only A2A messages, and human approved actions. Add write back to MES, QMS, CMMS, or ERP only after role based access, audit, rollback, and operational policy are validated.</p>
</section>
</main>
<footer class="footer">Generated by Factory Exception Agent Mesh.</footer>
</body>
</html>"""
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html_text, encoding="utf-8")


def load_triage(path: str | Path) -> Dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))
