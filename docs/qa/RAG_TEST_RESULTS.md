# RAG verification results

Run date: 2026-11-28 (client date, Africa/Tunis).

## Executed

- `python -m unittest discover -s tests -v` in `backend` using the existing Python 3.14 `.venv-ml`: 33 tests discovered. All 19 tests that do not require a database passed, including the three new copilot unit tests. Fourteen existing `PlatformTest` cases errored while opening the configured PostgreSQL connection (`PermissionError: [WinError 5]` at socket connect in this sandbox). They did not reach endpoint assertions.
- `python -m compileall -q app tests scripts`: passed.
- `npm run lint -- --no-warn-ignored`: started but did not complete within the tool window; targeted lint process was stopped after it remained unresponsive. Lint result is unverified.
- `tsc --noEmit`: passed.
- `git diff --check`: passed (Git emitted only line-ending and inaccessible global-ignore warnings).
- `alembic upgrade head --sql`: passed as an offline SQL render, including extension, dimension, RLS and table DDL. The database was not modified.

## Not verified / blocked

- PostgreSQL migration, pgvector extension availability and RLS behavior: database connection was blocked, so migration was not applied.
- `uv.lock` refresh for the added optional `rag` dependency group: attempted, but PyPI access failed with a sandbox socket denial. Run `uv lock` in a network-enabled development environment before using locked dependency synchronization.
- Local embedding model download/load, indexing against PostgreSQL, and retrieval ranking: not run; no indexed approved corpus was supplied and model dependencies/cache were not available for this verification.
- Groq generation and timeout/rate-limit behavior against provider: not run; no provider end-to-end check was performed.
- Browser end-to-end doctor scenario and live fallback: not run. Existing end-to-end test path requires a running authenticated backend and database.
- No retrieval relevance, recall@K, MRR/nDCG, citation entailment, latency or clinical validation scores are claimed. The corpus and reviewed evaluation ground truth do not yet exist.

The unit tests establish vector adapter dimension/operator behavior and strict prompt/output contract behavior only. They are not evidence of clinical performance.
