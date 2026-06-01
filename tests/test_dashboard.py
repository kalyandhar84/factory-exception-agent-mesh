import json
from pathlib import Path

from factory_mesh.dashboard import render_architecture, render_dashboard
from factory_mesh.data_store import EventStore
from factory_mesh.mesh import AgentMesh
from factory_mesh.simulator import simulate_events


def test_dashboard_and_architecture_render(tmp_path: Path):
    events, _ = simulate_events(count=80, seed=42)
    store = EventStore(events)
    triage = AgentMesh().triage(store).to_dict()
    dashboard_path = tmp_path / "dashboard.html"
    arch_path = tmp_path / "architecture.html"
    render_dashboard(store, triage, dashboard_path)
    render_architecture(arch_path)
    assert dashboard_path.exists()
    assert "Factory Exception Agent Mesh" in dashboard_path.read_text(encoding="utf-8")
    assert arch_path.exists()
    assert "Architecture Page" in arch_path.read_text(encoding="utf-8")
