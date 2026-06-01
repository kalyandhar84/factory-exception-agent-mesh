from factory_mesh.simulator import simulate_events


def test_simulator_generates_events_and_incidents():
    events, incidents = simulate_events(count=50, seed=7)
    assert len(events) == 50
    assert incidents
    assert all("event_id" in event for event in events)
    assert any(event["event_type"] == "quality.defect.detected" for event in events)
