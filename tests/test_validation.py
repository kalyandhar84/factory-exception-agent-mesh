from pathlib import Path

from factory_mesh.simulator import simulate_events, write_jsonl
from factory_mesh.validation import validate_event, validate_file


def test_validate_event_and_file(tmp_path: Path):
    events, _ = simulate_events(count=5, seed=1)
    assert validate_event(events[0]) == []
    path = tmp_path / "events.jsonl"
    write_jsonl(events, path)
    result = validate_file(path)
    assert result["valid"] is True
    assert result["valid_count"] == 5
