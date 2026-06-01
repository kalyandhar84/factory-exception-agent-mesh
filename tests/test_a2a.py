from factory_mesh.a2a import agent_cards


def test_agent_cards():
    cards = agent_cards()
    assert len(cards) >= 6
    assert any(card["agent_id"] == "supervisor-agent" for card in cards)
