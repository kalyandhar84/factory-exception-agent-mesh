from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}"


@dataclass
class FactoryEvent:
    event_id: str
    event_time: str
    event_type: str
    site_id: str
    line_id: str
    source_system: str
    severity: str = "info"
    equipment_id: Optional[str] = None
    order_id: Optional[str] = None
    product_id: Optional[str] = None
    lot_id: Optional[str] = None
    shift_id: Optional[str] = None
    payload: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AgentMessage:
    message_id: str
    timestamp: str
    sender: str
    recipient: str
    intent: str
    content: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class EvidenceCard:
    agent_id: str
    title: str
    severity: str
    confidence: float
    summary: str
    facts: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    source_event_ids: List[str] = field(default_factory=list)
    data: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class TriageResult:
    triage_id: str
    created_at: str
    site_id: str
    line_id: str
    exception_type: str
    severity: str
    priority_score: float
    confidence: float
    summary: str
    recommended_actions: List[str]
    human_approval_required: bool
    evidence_cards: List[EvidenceCard]
    a2a_messages: List[AgentMessage]
    open_questions: List[str] = field(default_factory=list)
    governance_notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        result = asdict(self)
        result["evidence_cards"] = [card.to_dict() for card in self.evidence_cards]
        result["a2a_messages"] = [message.to_dict() for message in self.a2a_messages]
        return result
