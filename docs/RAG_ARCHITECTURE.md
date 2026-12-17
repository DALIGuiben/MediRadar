# MediRadar Doctor Copilot architecture

The doctor copilot is an authenticated FastAPI feature at `POST /api/v1/doctor/copilot/ask`. It reuses the existing doctor session and role guard. The browser calls it through the existing same-origin `/api/backend` proxy.

Each request resolves an optional medicine name/code and region name against the catalogue and the authenticated doctor's `doctor_regions`. It reads the latest deterministic `ShortageRiskAssessment` and latest matching `ShortageAlert` directly from PostgreSQL. It does not read patient records, execute user SQL, or embed operational rows. A region named in a follow-up question overrides the remembered region only when it matches exactly one region authorized for that doctor.

Document search is a separate optional path. The selected pretrained model is `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, CPU, normalized embeddings, 384 dimensions. Its model card lists 50 languages, 384-dimensional output, the Apache 2.0 license, and basic `SentenceTransformer.encode` usage; that usage requires no special query/document prefix. [`Model card`](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2), [`Sentence Transformers encoding API`](https://www.sbert.net/docs/package_reference/sentence_transformer/model.html). The same local model and recorded configuration version are used by `backend/app/services/embedding_service.py` for indexing and queries. The model is not trained or fine-tuned. The score threshold is an initial operational setting, not a calibrated clinical threshold.

Approved document chunks are ranked by exact PostgreSQL pgvector cosine distance. Retrieval excludes pending, rejected, archived and non-doctor/public visibility records, and suppresses multiple chunks from the same source document. Operational evidence is never placed in the vector store. `doctor_data.knowledge_documents` and `doctor_data.knowledge_chunks` have RLS enabled without browser-facing policies; only the backend database path uses them. Supabase documents pgvector as a PostgreSQL extension for vector similarity search ([Supabase pgvector guide](https://supabase.com/docs/guides/database/extensions/pgvector)).

The existing Groq HTTP client, timeout, two-attempt bounded retry and in-process rate limiter are reused. The copilot prompt treats question and excerpts as untrusted data, requests French output, distinguishes live operational indicators from reference documents, prohibits substitution advice, and requires citation IDs. Pydantic validates output shape and IDs are checked against the actual retrieved sources. This checks source existence; it does not prove semantic entailment for each sentence. No answer is returned if the source list is empty, Groq fails, or citation validation fails. Evidence remains visible in those cases.

The UI keeps bounded practical context as the selected medicine and region for the active page. It does not persist chat contents. The next request refreshes evidence. The doctor can change region in the screen or ask about a different authorized region by name.

## Current limitations

- No trusted medical document corpus was supplied or automatically downloaded. Do not treat an empty knowledge base as coverage.
- There is no application administrator role. Document upload, reindexing and removal are operator CLI tasks; `--approve` is an explicit operator attestation.
- PDF text extraction requires the optional `pypdf` dependency; scanned PDF OCR is not part of this path.
- Similarity threshold has not been benchmark-calibrated. No retrieval quality scores are claimed.
- Groq answer generation was not verified against a live key in this environment.
- Citation ID validation does not replace a human-reviewed entailment evaluation.
- API-level rate limiting is inherited from the existing shared in-process Groq limiter, not distributed across multiple API workers.
