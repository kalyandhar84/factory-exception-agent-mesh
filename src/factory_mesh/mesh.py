from __future__ import annotations

from statistics import mean
from typing import Any, Dict, List, Optional

from .agents import EvidenceCard, MaintenanceAgent, ProductionAgent, QualityAgent, SafetyAgent, SupplyAgent, SEVERITY_ORDER
from .data_store import EventStore
from .models import AgentMessage, TriageResult, new_id, utc_now


class SupervisorAgent:
    agent_id = "supervisor-agent"
    display_name = "Supervisor Agent"

    def synthesize(self, context: Dict[str, Any], evidence_cards: List[EvidenceCard], messages: List[AgentMessage]) -> TriageResult:
        highest = max(evidence_cards, key=lambda card: SEVERITY_ORDER.get(card.severity, 0))
        severity_score = max(SEVERITY_ORDER.get(card.severity, 0) for card in evidence_cards)
        confidence = mean(card.confidence for card in evidence_cards) if evidence_cards else 0.0
        quality = next((card for card in evidence_cards if card.agent_id == "quality-agent"), None)
        maintenance = next((card for card in evidence_cards if card.agent_id == "maintenance-agent"), None)
        supply = next((card for card in evidence_cards if card.agent_id == "supply-agent"), None)
        production = next((card for card in evidence_cards if card.agent_id == "production-agent"), None)
        safety = next((card for card in evidence_cards if card.agent_id == "safety-agent"), None)

        exception_type = self._classify_exception(quality, maintenance, supply, production, safety)
        priority_score = self._priority_score(evidence_cards)
        actions = self._recommended_actions(evidence_cards, exception_type)
        open_questions = self._open_questions(evidence_cards, context)
        governance_notes = [
            "All high impact actions should remain human approved until your site validates policy and safety controls.",
            "Treat generated recommendations as decision support, not as a certified manufacturing execution instruction.",
            "Connect real systems through least privilege MCP tools and log all agent actions for auditability.",
        ]
        summary = (
            f"{exception_type.replace('_', ' ').title()} detected on {context.get('line_id')} at {context.get('site_id')}. "
            f"Top risk comes from {highest.title.lower()} with overall severity {self._severity_label(severity_score)}."
        )
        return TriageResult(
            triage_id=new_id("triage"),
            created_at=utc_now(),
            site_id=context.get("site_id", "unknown"),
            line_id=context.get("line_id", "unknown"),
            exception_type=exception_type,
            severity=self._severity_label(severity_score),
            priority_score=priority_score,
            confidence=round(confidence, 3),
            summary=summary,
            recommended_actions=actions,
            human_approval_required=priority_score >= 55 or severity_score >= 3,
            evidence_cards=evidence_cards,
            a2a_messages=messages,
            open_questions=open_questions,
            governance_notes=governance_notes,
        )

    def _severity_label(self, score: int) -> str:
        for label, value in SEVERITY_ORDER.items():
            if value == score:
                return label
        return "critical" if score > 4 else "info"

    def _classify_exception(
        self,
        quality: Optional[EvidenceCard],
        maintenance: Optional[EvidenceCard],
        supply: Optional[EvidenceCard],
        production: Optional[EvidenceCard],
        safety: Optional[EvidenceCard],
    ) -> str:
        q = SEVERITY_ORDER.get(quality.severity, 0) if quality else 0
        m = SEVERITY_ORDER.get(maintenance.severity, 0) if maintenance else 0
        s = SEVERITY_ORDER.get(supply.severity, 0) if supply else 0
        p = SEVERITY_ORDER.get(production.severity, 0) if production else 0
        ehs = SEVERITY_ORDER.get(safety.severity, 0) if safety else 0
        if ehs >= 3:
            return "safety_exception"
        if q >= 3 and (m >= 2 or s >= 2):
            return "quality_escape_risk"
        if q >= 3:
            return "scrap_spike"
        if m >= 3:
            return "maintenance_degradation"
        if s >= 3:
            return "supplier_lot_suspect"
        if p >= 3:
            return "line_down_or_schedule_risk"
        return "watchlist_exception"

    def _priority_score(self, cards: List[EvidenceCard]) -> float:
        if not cards:
            return 0.0
        score = 0.0
        for card in cards:
            score += SEVERITY_ORDER.get(card.severity, 0) * 12.5 * max(0.25, card.confidence)
        return round(min(100.0, score), 2)

    def _recommended_actions(self, cards: List[EvidenceCard], exception_type: str) -> List[str]:
        actions: List[str] = []
        if exception_type in {"quality_escape_risk", "scrap_spike"}:
            actions.append("Start containment for suspect product and hold affected lots until the quality leader approves disposition.")
        if exception_type in {"maintenance_degradation", "quality_escape_risk"}:
            actions.append("Dispatch maintenance to inspect the linked asset and confirm whether production can continue safely.")
        if exception_type == "supplier_lot_suspect" or any(card.agent_id == "supply-agent" and card.severity in {"medium", "high", "critical"} for card in cards):
            actions.append("Trace material usage by lot and block further consumption of suspect material until reviewed.")
        if exception_type == "line_down_or_schedule_risk":
            actions.append("Run a schedule recovery scenario and notify downstream stakeholders if customer commitments are at risk.")
        if exception_type == "safety_exception":
            actions.append("Apply local EHS stop work or area control procedure before restarting normal operations.")
        actions.append("Create a single exception record with evidence cards, owner, due time, and human approval checkpoint.")
        seen: List[str] = []
        for action in actions:
            if action not in seen:
                seen.append(action)
        return seen

    def _open_questions(self, cards: List[EvidenceCard], context: Dict[str, Any]) -> List[str]:
        questions = []
        if not context.get("lot_id"):
            questions.append("Which material lots were consumed during the first abnormal quality or process window?")
        if not context.get("equipment_id"):
            questions.append("Which primary asset or station should maintenance review first?")
        if all(SEVERITY_ORDER.get(card.severity, 0) < 3 for card in cards):
            questions.append("Should this remain a watchlist item or be escalated based on local policy?")
        questions.append("Who is the accountable human owner for containment, restart, and final disposition?")
        return questions


class AgentMesh:
    def __init__(self, agents: Optional[List[Any]] = None):
        self.agents = agents or [ProductionAgent(), QualityAgent(), MaintenanceAgent(), SupplyAgent(), SafetyAgent()]
        self.supervisor = SupervisorAgent()

    def infer_context(self, store: EventStore, line_id: Optional[str] = None) -> Dict[str, Any]:
        if line_id is None:
            line_scores: Dict[str, int] = {}
            for event in store.events:
                line = event.get("line_id", "unknown")
                severity = SEVERITY_ORDER.get(event.get("severity", "info"), 0)
                boost = 3 if event.get("event_type") in {"quality.defect.detected", "maintenance.alarm.raised", "supply.lot.risk"} else 1
                line_scores[line] = line_scores.get(line, 0) + severity * boost + 1
            line_id = max(line_scores.items(), key=lambda item: item[1])[0] if line_scores else "unknown"
        line_events = store.filter(line_id=line_id)
        site_id = line_events[0].get("site_id", "unknown") if line_events else "unknown"
        high_events = sorted(line_events, key=lambda event: SEVERITY_ORDER.get(event.get("severity", "info"), 0), reverse=True)
        def first(field: str) -> Optional[str]:
            for event in high_events:
                if event.get(field):
                    return event[field]
            return None
        return {
            "site_id": site_id,
            "line_id": line_id,
            "equipment_id": first("equipment_id"),
            "order_id": first("order_id"),
            "product_id": first("product_id"),
            "lot_id": first("lot_id"),
        }

    def triage(self, store: EventStore, line_id: Optional[str] = None) -> TriageResult:
        context = self.infer_context(store, line_id=line_id)
        messages: List[AgentMessage] = []
        evidence_cards: List[EvidenceCard] = []
        for agent in self.agents:
            request = AgentMessage(
                message_id=new_id("msg"),
                timestamp=utc_now(),
                sender="supervisor-agent",
                recipient=agent.agent_id,
                intent="request_evidence",
                content={"context": context, "question": f"Assess your domain risk for {context.get('line_id')}"},
            )
            messages.append(request)
            card = agent.analyze(store, context)
            evidence_cards.append(card)
            response = AgentMessage(
                message_id=new_id("msg"),
                timestamp=utc_now(),
                sender=agent.agent_id,
                recipient="supervisor-agent",
                intent="evidence_response",
                content={
                    "title": card.title,
                    "severity": card.severity,
                    "confidence": card.confidence,
                    "summary": card.summary,
                    "source_event_ids": card.source_event_ids,
                },
            )
            messages.append(response)
        return self.supervisor.synthesize(context, evidence_cards, messages)
