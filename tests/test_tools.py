from factory_mesh.data_store import EventStore
from factory_mesh.simulator import simulate_events
from factory_mesh.tools import FactoryMCPTools, tool_catalog


def test_tool_catalog_and_call():
    events, _ = simulate_events(count=100, seed=42)
    tools = FactoryMCPTools(EventStore(events))
    assert any(tool["name"] == "get_quality_defects" for tool in tool_catalog())
    result = tools.call("get_quality_defects", {"line_id": "line-a"})
    assert "events" in result
    assert "count" in result
