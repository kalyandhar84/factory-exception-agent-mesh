from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from .models import FactoryEvent


class EventStore:
    """Small in memory event store used by agents and MCP style tools."""

    def __init__(self, events: Iterable[Dict[str, Any]]):
        self.events: List[Dict[str, Any]] = list(events)

    @classmethod
    def from_jsonl(cls, path: str | Path) -> "EventStore":
        events: List[Dict[str, Any]] = []
        with Path(path).open("r", encoding="utf-8") as handle:
            for line_no, line in enumerate(handle, start=1):
                raw = line.strip()
                if not raw:
                    continue
                try:
                    events.append(json.loads(raw))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON on line {line_no} in {path}: {exc}") from exc
        return cls(events)

    @classmethod
    def from_json(cls, path: str | Path) -> "EventStore":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if isinstance(data, list):
            return cls(data)
        if isinstance(data, dict) and "events" in data:
            return cls(data["events"])
        raise ValueError("Expected a JSON array or an object with an events field")

    def to_jsonl(self, path: str | Path) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8") as handle:
            for event in self.events:
                handle.write(json.dumps(event, sort_keys=True) + "\n")

    def filter(
        self,
        *,
        site_id: Optional[str] = None,
        line_id: Optional[str] = None,
        event_type: Optional[str] = None,
        equipment_id: Optional[str] = None,
        severity: Optional[str] = None,
        lot_id: Optional[str] = None,
        order_id: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for event in self.events:
            if site_id and event.get("site_id") != site_id:
                continue
            if line_id and event.get("line_id") != line_id:
                continue
            if event_type and event.get("event_type") != event_type:
                continue
            if equipment_id and event.get("equipment_id") != equipment_id:
                continue
            if severity and event.get("severity") != severity:
                continue
            if lot_id and event.get("lot_id") != lot_id:
                continue
            if order_id and event.get("order_id") != order_id:
                continue
            results.append(event)
            if limit is not None and len(results) >= limit:
                break
        return results

    def latest_by_line(self) -> Dict[str, Dict[str, Any]]:
        latest: Dict[str, Dict[str, Any]] = {}
        for event in sorted(self.events, key=lambda item: item.get("event_time", "")):
            line_id = event.get("line_id") or "unknown"
            latest[line_id] = event
        return latest

    def event_type_counts(self) -> Dict[str, int]:
        return dict(Counter(event.get("event_type", "unknown") for event in self.events))

    def severity_counts(self) -> Dict[str, int]:
        return dict(Counter(event.get("severity", "info") for event in self.events))

    def lines(self) -> List[str]:
        return sorted({event.get("line_id", "unknown") for event in self.events})

    def sites(self) -> List[str]:
        return sorted({event.get("site_id", "unknown") for event in self.events})

    def equipment_ids(self) -> List[str]:
        return sorted({event.get("equipment_id") for event in self.events if event.get("equipment_id")})

    def metrics(self) -> Dict[str, Any]:
        by_line: Dict[str, Counter] = defaultdict(Counter)
        for event in self.events:
            by_line[event.get("line_id", "unknown")][event.get("event_type", "unknown")] += 1
        return {
            "event_count": len(self.events),
            "line_count": len(self.lines()),
            "equipment_count": len(self.equipment_ids()),
            "event_type_counts": self.event_type_counts(),
            "severity_counts": self.severity_counts(),
            "events_by_line": {line: dict(counts) for line, counts in by_line.items()},
        }


def normalize_event(raw: Dict[str, Any]) -> FactoryEvent:
    required = ["event_id", "event_time", "event_type", "site_id", "line_id", "source_system"]
    missing = [field for field in required if field not in raw]
    if missing:
        raise ValueError(f"Missing required event fields: {missing}")
    return FactoryEvent(
        event_id=raw["event_id"],
        event_time=raw["event_time"],
        event_type=raw["event_type"],
        site_id=raw["site_id"],
        line_id=raw["line_id"],
        source_system=raw["source_system"],
        severity=raw.get("severity", "info"),
        equipment_id=raw.get("equipment_id"),
        order_id=raw.get("order_id"),
        product_id=raw.get("product_id"),
        lot_id=raw.get("lot_id"),
        shift_id=raw.get("shift_id"),
        payload=raw.get("payload", {}),
    )
