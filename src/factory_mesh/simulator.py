from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

from .models import FactoryEvent, new_id


SITES = ["plant-01", "plant-02"]
LINES = ["line-a", "line-b", "line-c"]
PRODUCTS = ["product-alpha", "product-beta", "product-gamma"]
SUPPLIERS = ["supplier-red", "supplier-blue", "supplier-green"]
DEFECTS = ["burr", "scratch", "dimension_out_of_tolerance", "missing_component", "seal_leak"]
ALARM_CODES = ["DRV-104", "VIB-221", "PLC-019", "TMP-311", "PRS-088"]


def _event(
    *,
    event_time: datetime,
    event_type: str,
    site_id: str,
    line_id: str,
    source_system: str,
    severity: str = "info",
    equipment_id: str | None = None,
    order_id: str | None = None,
    product_id: str | None = None,
    lot_id: str | None = None,
    shift_id: str | None = None,
    payload: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    evt = FactoryEvent(
        event_id=new_id("evt"),
        event_time=event_time.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        event_type=event_type,
        site_id=site_id,
        line_id=line_id,
        source_system=source_system,
        severity=severity,
        equipment_id=equipment_id,
        order_id=order_id,
        product_id=product_id,
        lot_id=lot_id,
        shift_id=shift_id,
        payload=payload or {},
    )
    return evt.to_dict()


def simulate_events(count: int = 240, seed: int = 42, scenario: str = "scrap_spike") -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Generate a synthetic plant event stream with one or more exceptions."""
    rng = random.Random(seed)
    start = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(hours=6)
    events: List[Dict[str, Any]] = []
    incidents: List[Dict[str, Any]] = []

    hot_site = "plant-01"
    hot_line = "line-a"
    hot_equipment = "press-017"
    hot_order = "mo-2026-0601-042"
    hot_product = "product-alpha"
    hot_lot = "lot-supplier-red-7741"

    exception_start = start + timedelta(minutes=max(20, count // 4))
    exception_end = exception_start + timedelta(minutes=90)

    for idx in range(count):
        event_time = start + timedelta(minutes=idx * 2)
        site_id = rng.choice(SITES)
        line_id = rng.choice(LINES)
        product_id = rng.choice(PRODUCTS)
        equipment_id = f"{line_id}-asset-{rng.randint(1, 9):03d}"
        order_id = f"mo-2026-0601-{rng.randint(1, 90):03d}"
        lot_id = f"lot-{rng.choice(SUPPLIERS)}-{rng.randint(1000, 9999)}"
        shift_id = "shift-1" if event_time.hour < 15 else "shift-2"

        in_exception_window = exception_start <= event_time <= exception_end
        use_hot_context = in_exception_window and scenario in {"scrap_spike", "line_down", "supplier_quality"} and rng.random() < 0.72
        if use_hot_context:
            site_id = hot_site
            line_id = hot_line
            product_id = hot_product
            equipment_id = hot_equipment if rng.random() < 0.55 else f"{line_id}-asset-{rng.randint(1, 4):03d}"
            order_id = hot_order
            lot_id = hot_lot

        roll = rng.random()
        if use_hot_context and roll < 0.22:
            scrap_rate = round(rng.uniform(5.5, 12.0), 2)
            event = _event(
                event_time=event_time,
                event_type="quality.defect.detected",
                site_id=site_id,
                line_id=line_id,
                source_system="qms",
                severity="high" if scrap_rate > 9 else "medium",
                equipment_id=equipment_id,
                order_id=order_id,
                product_id=product_id,
                lot_id=lot_id,
                shift_id=shift_id,
                payload={
                    "defect_code": rng.choice(["dimension_out_of_tolerance", "burr"]),
                    "defect_count": rng.randint(8, 26),
                    "sample_size": 100,
                    "scrap_rate_pct": scrap_rate,
                    "control_limit_pct": 2.5,
                    "inspection_station": "qa-gate-02",
                },
            )
        elif use_hot_context and roll < 0.40:
            event = _event(
                event_time=event_time,
                event_type="maintenance.alarm.raised",
                site_id=site_id,
                line_id=line_id,
                source_system="cmms",
                severity=rng.choice(["medium", "high"]),
                equipment_id=hot_equipment,
                order_id=order_id,
                product_id=product_id,
                lot_id=lot_id,
                shift_id=shift_id,
                payload={
                    "alarm_code": rng.choice(["VIB-221", "TMP-311", "DRV-104"]),
                    "alarm_text": "abnormal vibration and temperature trend on forming press",
                    "repeat_count_2h": rng.randint(3, 9),
                    "maintenance_strategy": "inspect before restart",
                },
            )
        elif use_hot_context and roll < 0.55:
            event = _event(
                event_time=event_time,
                event_type="process.sensor.anomaly",
                site_id=site_id,
                line_id=line_id,
                source_system="historian",
                severity="medium",
                equipment_id=hot_equipment,
                order_id=order_id,
                product_id=product_id,
                lot_id=lot_id,
                shift_id=shift_id,
                payload={
                    "tag": "PRESS_017_VIBRATION_RMS",
                    "value": round(rng.uniform(7.5, 12.8), 2),
                    "unit": "mm_s",
                    "baseline": 3.4,
                    "z_score": round(rng.uniform(2.5, 5.2), 2),
                    "window_minutes": 15,
                },
            )
        elif use_hot_context and roll < 0.66:
            event = _event(
                event_time=event_time,
                event_type="supply.lot.risk",
                site_id=site_id,
                line_id=line_id,
                source_system="erp",
                severity="medium",
                equipment_id=None,
                order_id=order_id,
                product_id=product_id,
                lot_id=hot_lot,
                shift_id=shift_id,
                payload={
                    "supplier_id": "supplier-red",
                    "risk_reason": "incoming inspection noted dimensional variance on the same supplier lot",
                    "material_id": "component-bracket-88",
                    "open_po": "po-44219",
                    "quarantine_recommended": True,
                },
            )
        elif use_hot_context and roll < 0.78:
            event = _event(
                event_time=event_time,
                event_type="production.line.status",
                site_id=site_id,
                line_id=line_id,
                source_system="mes",
                severity="high" if scenario == "line_down" else "medium",
                equipment_id=equipment_id,
                order_id=order_id,
                product_id=product_id,
                lot_id=lot_id,
                shift_id=shift_id,
                payload={
                    "status": "running_at_risk" if scenario != "line_down" else "stopped",
                    "oee_pct": round(rng.uniform(49, 69), 1),
                    "actual_units": rng.randint(310, 520),
                    "planned_units": rng.randint(650, 780),
                    "schedule_delay_minutes": rng.randint(25, 95),
                },
            )
        else:
            event_type = rng.choice([
                "production.kpi.snapshot",
                "production.line.status",
                "quality.defect.detected",
                "maintenance.alarm.raised",
                "process.sensor.anomaly",
                "inventory.material.status",
                "workforce.shift.note",
                "safety.observation",
            ])
            if event_type == "production.kpi.snapshot":
                payload = {
                    "oee_pct": round(rng.uniform(72, 91), 1),
                    "actual_units": rng.randint(620, 820),
                    "planned_units": rng.randint(700, 850),
                    "scrap_rate_pct": round(rng.uniform(0.2, 2.7), 2),
                }
                severity = "info"
                source = "mes"
            elif event_type == "production.line.status":
                payload = {
                    "status": rng.choice(["running", "changeover", "minor_stop"]),
                    "oee_pct": round(rng.uniform(70, 90), 1),
                    "schedule_delay_minutes": rng.randint(0, 15),
                }
                severity = "info"
                source = "mes"
            elif event_type == "quality.defect.detected":
                scrap = round(rng.uniform(0.1, 3.4), 2)
                payload = {
                    "defect_code": rng.choice(DEFECTS),
                    "defect_count": rng.randint(1, 5),
                    "sample_size": 100,
                    "scrap_rate_pct": scrap,
                    "control_limit_pct": 2.5,
                    "inspection_station": f"qa-gate-{rng.randint(1, 4):02d}",
                }
                severity = "medium" if scrap > 2.5 else "info"
                source = "qms"
            elif event_type == "maintenance.alarm.raised":
                payload = {
                    "alarm_code": rng.choice(ALARM_CODES),
                    "alarm_text": "transient equipment alarm",
                    "repeat_count_2h": rng.randint(1, 3),
                    "maintenance_strategy": "monitor",
                }
                severity = rng.choice(["info", "medium"])
                source = "cmms"
            elif event_type == "process.sensor.anomaly":
                payload = {
                    "tag": f"{equipment_id.upper()}_TEMP_PV",
                    "value": round(rng.uniform(35, 68), 1),
                    "unit": "C",
                    "baseline": 45,
                    "z_score": round(rng.uniform(0.4, 2.2), 2),
                    "window_minutes": 15,
                }
                severity = "info"
                source = "historian"
            elif event_type == "inventory.material.status":
                payload = {
                    "material_id": f"component-{rng.randint(1, 30):03d}",
                    "available_qty": rng.randint(60, 600),
                    "required_qty_next_4h": rng.randint(40, 280),
                    "shortage_risk": rng.random() < 0.08,
                }
                severity = "medium" if payload["shortage_risk"] else "info"
                source = "erp"
            elif event_type == "workforce.shift.note":
                payload = {
                    "note_type": rng.choice(["handover", "training", "rework_note"]),
                    "note": rng.choice([
                        "operator noted slight vibration at end of previous shift",
                        "new material tote staging process started",
                        "changeover completed with no abnormal findings",
                    ]),
                }
                severity = "info"
                source = "shift_log"
            else:
                payload = {
                    "observation_type": rng.choice(["blocked_aisle", "ppe", "near_miss", "ergonomic"]),
                    "area": f"{line_id}-cell-{rng.randint(1, 4)}",
                    "immediate_action_taken": rng.choice([True, False]),
                }
                severity = rng.choice(["info", "medium"])
                source = "ehs"
            event = _event(
                event_time=event_time,
                event_type=event_type,
                site_id=site_id,
                line_id=line_id,
                source_system=source,
                severity=severity,
                equipment_id=equipment_id,
                order_id=order_id,
                product_id=product_id,
                lot_id=lot_id,
                shift_id=shift_id,
                payload=payload,
            )
        events.append(event)

    incidents.append({
        "incident_id": "inc-scrap-spike-line-a",
        "scenario": scenario,
        "site_id": hot_site,
        "line_id": hot_line,
        "equipment_id": hot_equipment,
        "order_id": hot_order,
        "product_id": hot_product,
        "lot_id": hot_lot,
        "started_at": exception_start.isoformat().replace("+00:00", "Z"),
        "description": "Synthetic exception where scrap rate rises while press vibration and supplier lot risk also appear.",
    })
    return events, incidents


def write_jsonl(events: List[Dict[str, Any]], path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as handle:
        for event in events:
            handle.write(json.dumps(event, sort_keys=True) + "\n")


def write_incidents(incidents: List[Dict[str, Any]], path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"incidents": incidents}, indent=2, sort_keys=True), encoding="utf-8")
