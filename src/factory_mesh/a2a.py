from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


def agent_cards(base_url: str = "http://localhost:8080") -> List[Dict[str, Any]]:
    return [
        _card(
            "production-agent",
            "Production Agent",
            "Assesses line status, OEE, throughput, order progress, and schedule impact.",
            ["assess_production_impact", "summarize_schedule_risk", "request_quality_context"],
            base_url,
        ),
        _card(
            "quality-agent",
            "Quality Agent",
            "Assesses defects, scrap spikes, control limit breaches, containment risk, and release readiness.",
            ["assess_quality_risk", "recommend_containment", "request_lot_history"],
            base_url,
        ),
        _card(
            "maintenance-agent",
            "Maintenance Agent",
            "Assesses alarms, sensor anomalies, repeat faults, and asset health risk.",
            ["assess_asset_health", "recommend_inspection", "request_process_window"],
            base_url,
        ),
        _card(
            "supply-agent",
            "Supply Agent",
            "Assesses supplier lots, inventory readiness, material genealogy, and supply continuity risk.",
            ["assess_lot_risk", "trace_material_usage", "recommend_material_hold"],
            base_url,
        ),
        _card(
            "safety-agent",
            "Safety Agent",
            "Assesses EHS observations and human risk signals for the affected area.",
            ["assess_safety_risk", "recommend_area_control", "request_supervisor_review"],
            base_url,
        ),
        _card(
            "supervisor-agent",
            "Supervisor Agent",
            "Synthesizes agent evidence, prioritizes the exception, and creates a human approved action plan.",
            ["triage_exception", "create_action_plan", "generate_executive_brief"],
            base_url,
        ),
    ]


def _card(agent_id: str, name: str, description: str, skills: List[str], base_url: str) -> Dict[str, Any]:
    return {
        "schema_version": "a2a-agent-card-0.1",
        "agent_id": agent_id,
        "name": name,
        "description": description,
        "endpoint": f"{base_url.rstrip('/')}/a2a/{agent_id}",
        "capabilities": skills,
        "modalities": ["text", "json"],
        "input_contract": {
            "context": "Factory exception context with site_id, line_id, equipment_id, order_id, product_id, and lot_id.",
            "evidence_request": "Natural language or structured question from another agent.",
        },
        "output_contract": {
            "evidence_card": "Agent scoped evidence card with severity, confidence, facts, recommendations, and source_event_ids.",
        },
        "trust_boundary": "Reference card only. Production use requires authentication, authorization, audit, and human approval policy.",
    }


def write_agent_cards(path: str | Path, base_url: str = "http://localhost:8080") -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"agent_cards": agent_cards(base_url)}, indent=2, sort_keys=True), encoding="utf-8")
