# RAG Architecture

RAG is used to ground agent recommendations in controlled manufacturing knowledge.

## Example knowledge sources

* SOPs
* Work instructions
* Control plans
* PFMEA and DFMEA documents
* Troubleshooting guides
* Maintenance manuals
* Quality alerts
* Lessons learned
* Supplier quality procedures
* EHS policies

## Starter implementation

The starter kit includes a local markdown search helper in `src/factory_mesh/rag.py`. It is intentionally simple so users can understand the pattern without a vector database.

Run:

```powershell
factorymesh rag "scrap spike supplier lot containment" --limit 3
```

## Production upgrade path

Replace the local keyword retriever with Azure AI Search, a vector database, Fabric, Databricks, PostgreSQL pgvector, or another enterprise search layer. Add document versioning, approvals, expiration, access control, and citations.
