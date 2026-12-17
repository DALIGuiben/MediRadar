# RAG setup

## Dependencies and database

From `backend`, install the optional RAG dependencies into the active environment with `uv pip install 'sentence-transformers>=5.0,<6' 'pypdf>=5.0,<7'`. They are declared in the `rag` optional dependency group. First model use downloads the selected model unless `RAG_MODEL_PATH` points to a local copy. Do not place model files or API keys in source control. Regenerate `uv.lock` with `uv lock` when dependency resolution is available.

Apply migrations using the existing database URL: `uv run alembic upgrade head`. Migration `b26b8207d042` installs the PostgreSQL `vector` extension in `public` if needed and creates the RLS-protected knowledge tables under `doctor_data`. It intentionally leaves the shared extension installed on downgrade. Supabase permissions must allow the migration role to create/use the extension; resolve that with the database operator before deployment.

Set these backend environment values to opt in:

```env
RAG_ENABLED=true
RAG_TOP_K=5
RAG_MIN_SIMILARITY=0.45
RAG_EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
RAG_EMBEDDING_VERSION=paraphrase-multilingual-MiniLM-L12-v2:384-v1
RAG_MODEL_PATH=
LLM_ENABLED=true
GROQ_API_KEY=<server-only secret>
```

LLM remains disabled by default. `RAG_ENABLED` also defaults to false. Never use `NEXT_PUBLIC_` for backend secrets.

## Index a document

```powershell
uv run python scripts/ingest_knowledge.py .\approved-reference.pdf --title "Official reference title" --organization "Issuing organization" --source-url "https://official.example/reference" --language fr
```

This creates/updates a pending document. After verifying authority, rights, date, text extraction and intended professional use, rerun with `--approve` to index and approve it. The checksum prevents duplicate records; re-indexing replaces chunks. Document removal cascades to chunks. Keep originals and licensing records in the institution's controlled storage. There is no web upload or public approval endpoint.

An operator can also set `--status rejected` or `--status archived`; removal cascades by document UUID:

```powershell
uv run python scripts/ingest_knowledge.py --remove-document <document-uuid>
```

## Endpoints

- `POST /api/v1/doctor/copilot/ask` accepts `question`, optional `medicine`, and optional `region` (names only; doctor region is revalidated).
- `GET /api/v1/doctor/copilot/status` reports feature configuration to an authenticated doctor.

The `POST` response contains the grounded answer when available, validated citation IDs, operational/document sources, and a clear reason when answer generation cannot run. Source IDs are response-local references. Never use client IDs for authorization.

## Checks

From backend: `uv run python -m unittest discover -s tests -v`. From repository root: `npm run lint` and `npx tsc --noEmit`.
