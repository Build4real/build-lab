# Local document question answering

**Difficulty:** Advanced · **Timebox:** 1–2 weeks · **Audience:** AI builders

**Problem:** A small fictional organization wants search and cited answers over its public handbook, without sending data to a third party.

**Deliver:** Python retrieval pipeline with a synthetic Markdown handbook, keyword/BM25 baseline, optional locally installed open-weight model (check its model license separately) and a simple CLI. Start with a deterministic extractive answer, so no model download or GPU is required for acceptance. Store document ID, chunk ID and offsets. Local models are an optional extension.

**Acceptance tests:**
- At least 20 synthetic question/expected-citation pairs; measure retrieval hit@3, with a baseline threshold of 80% and publish the test data.
- Every returned quote is an exact source span and has a resolvable citation.
- Unknown questions abstain; misleading document text cannot execute tools or override instructions.
- Empty or malformed input is handled without remote calls and no private data is included.
- Repeated runs return stable ranking in deterministic mode; document index is rebuildable from scratch.

**Demo:** Ask a known policy question and an unsupported question; show cited source and abstention. Do not claim LLM quality from retrieval-only scores.
