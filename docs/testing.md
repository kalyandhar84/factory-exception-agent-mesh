# Testing

The test suite validates the simulator, agent mesh, MCP style tools, RAG helper, dashboard generation, and schema validation.

Run:

```powershell
pytest
```

Recommended future tests:

* Scenario based golden files for known exceptions.
* Prompt evaluation for model based agents.
* Tool permission tests.
* Prompt injection tests against RAG documents.
* Performance tests for large event stores.
