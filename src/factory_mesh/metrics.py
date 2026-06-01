from __future__ import annotations

from typing import Any, Dict

from .data_store import EventStore


def event_metrics(store: EventStore) -> Dict[str, Any]:
    metrics = store.metrics()
    metrics["high_risk_event_count"] = sum(1 for event in store.events if event.get("severity") in {"high", "critical"})
    metrics["exception_candidate_lines"] = sorted(
        {
            event.get("line_id", "unknown")
            for event in store.events
            if event.get("severity") in {"medium", "high", "critical"}
        }
    )
    return metrics
