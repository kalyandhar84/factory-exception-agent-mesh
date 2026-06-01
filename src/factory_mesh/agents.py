from __future__ import annotations

from collections import Counter
from statistics import mean
from typing import Any, Dict, List

from .data_store import EventStore
from .models import EvidenceCard


SEVERITY_ORDER = {"info": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}


def _line_events(store: EventStore, context: Dict[str, Any]) -> List[Dict[str, Any]]:
    return store.filter(site_id=context.get("site_id"), line_id=context.get("line_id"))


def _payload_number(event: Dict[str, Any], key: str, default: float = 0.0) -> float:
    value = event.get("payload", {}).get(key, default)
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


class BaseAgent:
    agent_id = "base-agent"
    display_name = "Base Agent"
    focus_area = "general"

    def analyze(self, store: EventStore, context: Dict[str, Any]) -> EvidenceCard:
        raise NotImplementedError


class ProductionAgent(BaseAgent):
    agent_id = "production-agent"
    display_name = "Production Agent"
    focus_area = "MES schedule and throughput"

    def analyze(self, store: EventStore, context: Dict[str, Any]) -> EvidenceCard:
        events = _line_events(store, context)
        production = [event for event in events if event.get("source_system") == "mes" or event.get("event_type", "").startswith("production")]
        delays = [_payload_number(event, "schedule_delay_minutes") for event in production]
        oee_values = [_payload_number(event, "oee_pct") for event in production if "oee_pct" in event.get("payload", {})]
        stopped = [event for event in production if event.get("payload", {}).get("status") == "stopped"]
        risky = [event for event in production if event.get("payload", {}).get("status") in {"running_at_risk", "minor_stop"}]

        max_delay = max(delays) if delays else 0
        avg_oee = mean(oee_values) if oee_values else 0
        severity = "high" if stopped or max_delay >= 60 else "medium" if max_delay >= 25 or avg_oee < 70 else "info"
        confidence = 0.87 if production else 0.35
        facts = [
            f"Production events reviewed: {len(production)}",
            f"Average OEE observed: {avg_oee:.1f}%" if oee_values else "No OEE values found",
            f"Maximum schedule delay: {max_delay:.0f} minutes",
            f"Stopped events: {len(stopped)}",
            f"Running at risk or minor stop events: {len(risky)}",
        ]
        recommendations = []
        if severity in {"high", "critical"}:
            recommendations.extend([
                "Open a supervisor led production exception and protect downstream customer commitments.",
                "Compare current order progress against the next four hours of schedule demand.",
            ])
        elif severity == "medium":
            recommendations.append("Monitor line recovery and validate whether overtime or resequencing is needed.")
        else:
            recommendations.append("No production escalation needed from current evidence.")
        return EvidenceCard(
            agent_id=self.agent_id,
            title="Production impact assessment",
            severity=severity,
            confidence=confidence,
            summary=f"Production impact is {severity} for {context.get('line_id')} with {max_delay:.0f} minute maximum delay.",
            facts=facts,
            recommendations=recommendations,
            source_event_ids=[event["event_id"] for event in production[-10:]],
            data={"average_oee_pct": avg_oee, "max_delay_minutes": max_delay},
        )


class QualityAgent(BaseAgent):
    agent_id = "quality-agent"
    display_name = "Quality Agent"
    focus_area = "QMS defects and containment"

    def analyze(self, store: EventStore, context: Dict[str, Any]) -> EvidenceCard:
        events = _line_events(store, context)
        defects = [event for event in events if event.get("event_type") == "quality.defect.detected"]
        scrap_rates = [_payload_number(event, "scrap_rate_pct") for event in defects if "scrap_rate_pct" in event.get("payload", {})]
        high_defects = [event for event in defects if SEVERITY_ORDER.get(event.get("severity", "info"), 0) >= 2]
        defect_codes = Counter(event.get("payload", {}).get("defect_code", "unknown") for event in defects)
        max_scrap = max(scrap_rates) if scrap_rates else 0
        severity = "critical" if max_scrap >= 10 else "high" if max_scrap >= 5 or len(high_defects) >= 6 else "medium" if max_scrap > 2.5 else "info"
        confidence = 0.91 if defects else 0.38
        top_code = defect_codes.most_common(1)[0][0] if defect_codes else "none"
        facts = [
            f"Quality defect events reviewed: {len(defects)}",
            f"Maximum scrap rate: {max_scrap:.2f}%",
            f"Most common defect code: {top_code}",
            f"Medium or higher quality events: {len(high_defects)}",
        ]
        recommendations = []
        if severity in {"high", "critical"}:
            recommendations.extend([
                "Start containment for suspect product and hold affected lots until disposition.",
                "Compare defect pattern against control plan, inspection records, and recent process changes.",
            ])
        elif severity == "medium":
            recommendations.append("Increase sampling and verify the defect trend before release to downstream operations.")
        else:
            recommendations.append("No immediate quality containment indicated from current evidence.")
        return EvidenceCard(
            agent_id=self.agent_id,
            title="Quality containment assessment",
            severity=severity,
            confidence=confidence,
            summary=f"Quality risk is {severity}; top defect is {top_code} with max scrap {max_scrap:.2f}%.",
            facts=facts,
            recommendations=recommendations,
            source_event_ids=[event["event_id"] for event in defects[-12:]],
            data={"max_scrap_rate_pct": max_scrap, "top_defect_code": top_code},
        )


class MaintenanceAgent(BaseAgent):
    agent_id = "maintenance-agent"
    display_name = "Maintenance Agent"
    focus_area = "CMMS alarms and historian signals"

    def analyze(self, store: EventStore, context: Dict[str, Any]) -> EvidenceCard:
        events = _line_events(store, context)
        alarms = [event for event in events if event.get("event_type") == "maintenance.alarm.raised"]
        anomalies = [event for event in events if event.get("event_type") == "process.sensor.anomaly"]
        repeat_counts = [_payload_number(event, "repeat_count_2h") for event in alarms]
        z_scores = [_payload_number(event, "z_score") for event in anomalies]
        max_repeat = max(repeat_counts) if repeat_counts else 0
        max_z = max(z_scores) if z_scores else 0
        alarm_codes = Counter(event.get("payload", {}).get("alarm_code", "unknown") for event in alarms)
        severity = "critical" if max_repeat >= 8 and max_z >= 4 else "high" if max_repeat >= 5 or max_z >= 3 else "medium" if alarms or anomalies else "info"
        confidence = 0.89 if alarms or anomalies else 0.32
        top_alarm = alarm_codes.most_common(1)[0][0] if alarm_codes else "none"
        facts = [
            f"Maintenance alarms reviewed: {len(alarms)}",
            f"Sensor anomalies reviewed: {len(anomalies)}",
            f"Maximum repeated alarm count in two hours: {max_repeat:.0f}",
            f"Maximum anomaly z score: {max_z:.2f}",
            f"Most frequent alarm code: {top_alarm}",
        ]
        recommendations = []
        if severity in {"high", "critical"}:
            recommendations.extend([
                "Dispatch maintenance to inspect the equipment before continuing extended production.",
                "Review the alarm history and verify whether the asset should be locked out under local procedure.",
            ])
        elif severity == "medium":
            recommendations.append("Create a maintenance observation and trend the asset during the next production window.")
        else:
            recommendations.append("No maintenance escalation indicated from current evidence.")
        source_ids = [event["event_id"] for event in (alarms + anomalies)[-12:]]
        return EvidenceCard(
            agent_id=self.agent_id,
            title="Maintenance and asset health assessment",
            severity=severity,
            confidence=confidence,
            summary=f"Maintenance risk is {severity}; top alarm {top_alarm}, max z score {max_z:.2f}.",
            facts=facts,
            recommendations=recommendations,
            source_event_ids=source_ids,
            data={"max_repeat_count_2h": max_repeat, "max_z_score": max_z, "top_alarm_code": top_alarm},
        )


class SupplyAgent(BaseAgent):
    agent_id = "supply-agent"
    display_name = "Supply Agent"
    focus_area = "ERP material and supplier lot risk"

    def analyze(self, store: EventStore, context: Dict[str, Any]) -> EvidenceCard:
        events = _line_events(store, context)
        lot_id = context.get("lot_id")
        lot_events = store.filter(lot_id=lot_id) if lot_id else []
        supply_risks = [event for event in (lot_events or events) if event.get("event_type") == "supply.lot.risk"]
        shortages = [event for event in events if event.get("event_type") == "inventory.material.status" and event.get("payload", {}).get("shortage_risk")]
        severity = "high" if any(event.get("payload", {}).get("quarantine_recommended") for event in supply_risks) else "medium" if supply_risks or shortages else "info"
        confidence = 0.84 if supply_risks or shortages else 0.36
        facts = [
            f"Supplier lot risk events: {len(supply_risks)}",
            f"Material shortage risk events: {len(shortages)}",
            f"Context lot id: {lot_id or 'not provided'}",
        ]
        suppliers = Counter(event.get("payload", {}).get("supplier_id", "unknown") for event in supply_risks)
        if suppliers:
            facts.append(f"Most referenced supplier: {suppliers.most_common(1)[0][0]}")
        recommendations = []
        if severity == "high":
            recommendations.extend([
                "Quarantine suspect material and validate where used before additional consumption.",
                "Ask supplier quality to review incoming inspection records and lot genealogy.",
            ])
        elif severity == "medium":
            recommendations.append("Check material readiness and supplier lot history before releasing the next order.")
        else:
            recommendations.append("No material or supplier escalation indicated from current evidence.")
        return EvidenceCard(
            agent_id=self.agent_id,
            title="Supply and lot traceability assessment",
            severity=severity,
            confidence=confidence,
            summary=f"Supply risk is {severity} with {len(supply_risks)} lot risk events and {len(shortages)} shortage signals.",
            facts=facts,
            recommendations=recommendations,
            source_event_ids=[event["event_id"] for event in (supply_risks + shortages)[-10:]],
            data={"supply_risk_count": len(supply_risks), "shortage_count": len(shortages)},
        )


class SafetyAgent(BaseAgent):
    agent_id = "safety-agent"
    display_name = "Safety Agent"
    focus_area = "EHS observations and human risk"

    def analyze(self, store: EventStore, context: Dict[str, Any]) -> EvidenceCard:
        events = _line_events(store, context)
        observations = [event for event in events if event.get("event_type") == "safety.observation"]
        near_miss = [event for event in observations if event.get("payload", {}).get("observation_type") == "near_miss"]
        medium_or_high = [event for event in observations if SEVERITY_ORDER.get(event.get("severity", "info"), 0) >= 2]
        severity = "high" if len(near_miss) >= 2 else "medium" if near_miss or medium_or_high else "info"
        confidence = 0.76 if observations else 0.30
        facts = [
            f"Safety observations reviewed: {len(observations)}",
            f"Near miss observations: {len(near_miss)}",
            f"Medium or higher safety events: {len(medium_or_high)}",
        ]
        recommendations = []
        if severity == "high":
            recommendations.extend([
                "Pause the affected area if required by local EHS policy and complete immediate risk assessment.",
                "Verify physical separation, signage, lockout boundaries, and supervisor communication.",
            ])
        elif severity == "medium":
            recommendations.append("Review the observation with the area leader before restarting normal flow.")
        else:
            recommendations.append("No immediate safety escalation indicated from current evidence.")
        return EvidenceCard(
            agent_id=self.agent_id,
            title="Safety and human risk assessment",
            severity=severity,
            confidence=confidence,
            summary=f"Safety risk is {severity} with {len(near_miss)} near miss observations.",
            facts=facts,
            recommendations=recommendations,
            source_event_ids=[event["event_id"] for event in observations[-8:]],
            data={"near_miss_count": len(near_miss)},
        )
