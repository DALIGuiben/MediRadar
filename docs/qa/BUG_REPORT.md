# QA Bug Report

## QA-001: RxNorm importer CLI could not resolve `app`
- **Severity:** High; blocked the catalog import.
- **Reproduction:** Execute `python scripts/import_rxnorm.py <dataset> --release 2026-11-02` from `backend`.
- **Expected:** Import starts.
- **Actual:** `No module named 'app'` before any database write.
- **Root cause:** Running a script inside `scripts/` put that directory, not the backend root, on `sys.path`.
- **Fix:** Add the resolved backend root to `sys.path`.
- **Retest:** Three importer unit tests pass; import completed; repeat import completed and aggregate counts stayed unchanged.

## QA-002: Doctor substitution loaded all medication rows
- **Severity:** High; unbounded response and slow doctor page after catalog integration.
- **Reproduction:** Open `/medecin/substitutions`; it fetched `/doctor/medicines` with no query or limit.
- **Expected:** Bounded shared catalog search with RxNorm identifiers.
- **Actual:** Entire catalog was fetched and response omitted RxNorm metadata.
- **Root cause:** Doctor-specific service used an unbounded select and frontend local-only filtering.
- **Fix:** Added case-insensitive prefix search, offset/limit (max 100), latest release selection and RxNorm fields; doctor UI now debounces API search and requests 20 results.
- **Retest:** Cross-role database integration test matched canonical RxCUIs and checked pagination; TypeScript/lint/build pass.

## QA-003: RxNorm inflated the monitored-medicine metric
- **Severity:** Medium; misleading dashboard statistic.
- **Root cause:** Doctor dashboard counted all Medicine rows after catalog import.
- **Fix:** Metric counts local MediRadar medicines with no RxCUI.
- **Retest:** Doctor dashboard integration test still reports the seeded local count after import.

## QA-004: Stock concurrency test assumed the first alphabetical product had stock
- **Severity:** Low; test regression.
- **Actual:** First suite run selected an untracked RxNorm row without an `updatedAt`, so stale-version behavior was not exercised.
- **Fix:** Test searches the seeded Metformine products and selects an existing stock row.
- **Retest:** Final backend suite: 19 tests passed.

## QA-005: SQLAlchemy metadata omitted migration indexes
- **Severity:** Medium; Alembic drift check failed.
- **Fix:** Declared the `rxnorm_tty` and case-insensitive expression indexes in model metadata.
- **Retest:** `alembic check` reports `No new upgrade operations detected.`

## QA-006: Whitespace-only catalog search became a wildcard
- **Severity:** Low; confusing search semantics and unnecessary broad query.
- **Fix:** Only filter when `q.strip()` is non-empty; cap query length at 200 characters.
- **Retest:** Transactional API test confirms empty and whitespace search return the same page and oversized search is rejected.


## QA-007: Model failure path rolled back an already committed Community post

- **Severity:** High; could return 503 and prevent failure-state retrieval when NLP inference failed.
- **Reproduction:** Create a Community post with a test analyzer that raises during inference.
- **Expected:** Keep the already committed post and persist analysis status `failed`.
- **Actual:** The failure branch called `session.rollback()` despite having no pending inference writes; the API returned 503 in the rollback-wrapped integration test.
- **Root cause:** Unnecessary rollback after the post and pending analysis had already been committed.
- **Fix:** Removed the rollback from the inference exception branch; if failure-state persistence itself fails, its existing inner handler still rolls back.
- **Retest:** Simulated failure returned 201, and both the post and `failed` analysis state were reread; complete backend suite passed 19/19.
