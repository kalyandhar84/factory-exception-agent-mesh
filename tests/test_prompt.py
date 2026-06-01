from factory_mesh.azure_openai import supervisor_prompt


def test_supervisor_prompt_contains_actions():
    prompt = supervisor_prompt({
        "summary": "Test exception",
        "severity": "high",
        "recommended_actions": ["Hold suspect lots"],
        "evidence_cards": [{"agent_id": "quality-agent", "severity": "high", "confidence": 0.9, "summary": "Scrap spike"}],
    })
    assert "Hold suspect lots" in prompt
    assert "quality-agent" in prompt
