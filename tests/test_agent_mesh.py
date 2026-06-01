from factory_mesh.data_store import EventStore
from factory_mesh.mesh import AgentMesh
from factory_mesh.simulator import simulate_events


def test_agent_mesh_triage_has_evidence_cards():
    events, _ = simulate_events(count=180, seed=42)
    result = AgentMesh().triage(EventStore(events))
    data = result.to_dict()
    assert data["exception_type"] in {"quality_escape_risk", "scrap_spike", "maintenance_degradation", "watchlist_exception", "line_down_or_schedule_risk", "supplier_lot_suspect", "safety_exception"}
    assert len(data["evidence_cards"]) == 5
    assert len(data["a2a_messages"]) == 10
    assert data["recommended_actions"]
