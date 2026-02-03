# ABE data ingestion pipeline

This folder mirrors the structure of `CryptoAgent_ct02/scripts/data_pipelines/dp` but is scoped to ABE.

What it is for:
- Prepare ABE markdown docs for vector search (Milvus)
- Provide local test scripts for ingestion and retrieval

Quick start (local Milvus-lite):
1) Set `QWEN_API_KEY` in your environment
2) Run `python scripts/data_pipelines/abe/test.py`
3) Run `python scripts/data_pipelines/abe/test_retrieval.py`

Notes:
- `test.py` ingests `doc/deepwiki` by default. Change `ABE_DOC_SUBDIR` to include other folders like `rules`.
- `retrieval.py` uses the same collection and Milvus URI as the test scripts by default.
- If you want to rebuild a collection, drop it first (Milvus does not overwrite by default).
