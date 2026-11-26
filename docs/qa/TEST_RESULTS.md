# QA Test Results

Status is based on observed execution. `NOT RUN`, `BLOCKED`, and `NOT IMPLEMENTED` are not passes.

| ID | Status | Actual result | Evidence |
|---|---|---|---|
| `MED-001` | PASS | Imported release 2026-11-02 successfully: 50,525 concepts, 20,197 products, 233,598 relationships. | Execution or observation documented above. |
| `MED-002` | PASS | Read-only connection confirmed configured Supabase PostgreSQL and doctor_data schema. | Execution or observation documented above. |
| `MED-003` | PASS | Database has 50,525 RxNorm concepts and 20,197 RxNorm-backed medicine rows. | Execution or observation documented above. |
| `MED-004` | PASS | 20,197 selectable SCD/SBD products; source and DB counts match. | Execution or observation documented above. |
| `MED-005` | PASS | Filtered source totals match actual DB: 50,525 concepts / 20,197 products / 233,598 relationships. | Execution or observation documented above. |
| `MED-006` | PASS | 50,525 RxCUI rows are unique; 233,598 relation edges are unique. | Execution or observation documented above. |
| `MED-007` | PASS | Unique constraints/indexes verified; Alembic check reports no drift. | Execution or observation documented above. |
| `MED-008` | PASS | The source parser extracted RxNorm names and an authenticated database-backed Metformin search returned catalog records. | Observed in transactional API tests or source/database verification. |
| `MED-009` | PASS | 12,098 SCD concepts. | Execution or observation documented above. |
| `MED-010` | PASS | 8,099 SBD concepts. | Execution or observation documented above. |
| `MED-011` | PASS | Supporting types SCDC/SBDC/IN/PIN/MIN/BN/DF/DFG total 30,328 concepts; relationships retained. | Execution or observation documented above. |
| `MED-012` | PASS | All 20,197 product medicine rows have dosage and form populated. | Execution or observation documented above. |
| `MED-013` | PASS | All 10 legacy medicines remain with null RxCUI. | Execution or observation documented above. |
| `MED-014` | PASS | Same release imported twice; final counts and distinct counts stayed unchanged. | Execution or observation documented above. |
| `MED-015` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `MED-016` | PASS | Catalog limit max 100; doctor search limit max 100; autocomplete requests 20. | Execution or observation documented above. |
| `MED-017` | PASS | Transactional cross-role test matched case-insensitive Metformin/metformin RxCUI sets. | Execution or observation documented above. |
| `MED-018` | PASS | Prefix search tested against imported data with bounded pages. | Execution or observation documented above. |
| `MED-019` | PASS | Empty and whitespace queries match; >200-character search rejected with 422. | Execution or observation documented above. |
| `MED-020` | PASS | One read-only prefix query returned 20 results in 111.79 ms (spot measurement, not load test). | Execution or observation documented above. |
| `DOC-MED-001` | PASS | Doctor demo login succeeded in PostgreSQL API suite. | Execution or observation documented above. |
| `DOC-MED-002` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-MED-003` | NOT RUN | Doctor API search was exercised, but the browser autocomplete interaction was not tested. | Not executed at UI/full database scan level. |
| `DOC-MED-004` | PASS | Generic prefix search returned RxNorm-backed records. | Execution or observation documented above. |
| `DOC-MED-005` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-MED-006` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-MED-007` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-MED-008` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-MED-009` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-MED-010` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PHA-MED-001` | PASS | Pharmacy demo login succeeded. | Execution or observation documented above. |
| `PHA-MED-002` | PASS | Inventory stock endpoint loaded in integration tests. | Execution or observation documented above. |
| `PHA-MED-003` | PASS | Pharmacist search matched shared catalog RxCUIs. | Execution or observation documented above. |
| `PHA-MED-004` | PASS | Generic prefix search returned RxNorm-backed records. | Execution or observation documented above. |
| `PHA-MED-005` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PHA-MED-006` | PASS | A previously untracked RxNorm product was added to pharmacy stock and read back in the rollback-wrapped test. | Observed in final test/build run. |
| `PHA-MED-007` | PASS | The new stock row returned the same canonical RxCUI and medicine UUID as the selected catalog product. | Observed in final test/build run. |
| `PHA-MED-008` | PASS | Stock quantity update passed in rollback-wrapped integration test. | Execution or observation documented above. |
| `PHA-MED-009` | PASS | Read-after-update confirmed persisted quantity in same transaction. | Execution or observation documented above. |
| `PHA-MED-010` | PASS | Second pharmacy stock value was unchanged after update. | Execution or observation documented above. |
| `PHA-MED-011` | PASS | Before the pharmacist update, the RxNorm product had null quantity and status; catalog membership did not imply stock. | Observed in final test/build run. |
| `PHA-MED-012` | PASS | Stock creation referenced the selected product UUID and returned its canonical RxCUI. | Observed in final test/build run. |
| `PAT-MED-001` | PASS | Patient demo login succeeded. | Execution or observation documented above. |
| `PAT-MED-002` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-MED-003` | PASS | Patient endpoint returned shared RxNorm-backed search results. | Execution or observation documented above. |
| `PAT-MED-004` | NOT RUN | Patient API search was exercised; selecting a result in the browser was not tested. | Not executed at UI/full database scan level. |
| `PAT-MED-005` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `PAT-MED-006` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-MED-007` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-MED-008` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-MED-009` | PASS | Role tests reject patient attempts to use pharmacy-only APIs. | Execution or observation documented above. |
| `AUTH-001` | PASS | New patient registration passed in rollback-wrapped integration test. | Execution or observation documented above. |
| `AUTH-002` | PASS | Registration integration test created the new user; the user then logged in successfully. | Observed in transactional API tests or source/database verification. |
| `AUTH-003` | PASS | Registration created the patient profile; the new account dashboard returned successfully with no implicit doctor link. | Observed in transactional API tests or source/database verification. |
| `AUTH-004` | PASS | The registration response and role-protected patient endpoint confirmed the patient role; an admin role was rejected with 422. | Observed in transactional API tests or source/database verification. |
| `AUTH-005` | PASS | Duplicate registration returned 409. | Execution or observation documented above. |
| `AUTH-006` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AUTH-007` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AUTH-008` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AUTH-009` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AUTH-010` | PASS | Login response had no password field; patient response had no password_hash. | Execution or observation documented above. |
| `AUTH-011` | PASS | Valid login passed. | Execution or observation documented above. |
| `AUTH-012` | PASS | Invalid password returned 401. | Execution or observation documented above. |
| `AUTH-013` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AUTH-014` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AUTH-015` | PASS | Logout revoked old access token. | Execution or observation documented above. |
| `AUTH-016` | PASS | Protected route without session returned 401. | Execution or observation documented above. |
| `AUTH-017` | PASS | Patient?doctor and doctor?pharmacy calls returned 403. | Execution or observation documented above. |
| `AUTH-018` | PASS | Pharmacy?patient call returned 403. | Execution or observation documented above. |
| `AUTH-019` | PASS | Doctor/pharmacy role boundary returned 403. | Execution or observation documented above. |
| `AUTH-020` | NOT RUN | Refresh-token rotation passed, but browser page-refresh behavior was not tested. | Not executed at UI/full database scan level. |
| `PAT-001` | PASS | Newly registered fictional patient could read empty dashboard through API. | Execution or observation documented above. |
| `PAT-002` | PASS | Patient dashboard endpoint returned expected data. | Execution or observation documented above. |
| `PAT-003` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-004` | PASS | New account had no fabricated treatments. | Execution or observation documented above. |
| `PAT-005` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-006` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-007` | PASS | Seeded patient dashboard loaded treatment data. | Execution or observation documented above. |
| `PAT-008` | PASS | Patient dashboard values came from database. | Execution or observation documented above. |
| `PAT-009` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-010` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-011` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-012` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `PAT-013` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-014` | PASS | Patient treatment list endpoint returned current prescription-linked medicines. | Execution or observation documented above. |
| `PAT-015` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `PAT-016` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-017` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-018` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-019` | NOT RUN | Patient alert API was exercised; opening the rendered alerts page was not tested. | Not executed at UI/full database scan level. |
| `PAT-020` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-021` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-022` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-023` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PAT-024` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-001` | PASS | Doctor demo login passed. | Execution or observation documented above. |
| `DOC-002` | PASS | Doctor dashboard integration test passed. | Execution or observation documented above. |
| `DOC-003` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-004` | PASS | Doctor catalog query returned RxNorm results. | Execution or observation documented above. |
| `DOC-005` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `DOC-006` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `DOC-007` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `DOC-008` | PASS | Doctor read authorized patient and prescription records. | Execution or observation documented above. |
| `DOC-009` | PASS | Doctor requesting another doctor?s patient received 404. | Execution or observation documented above. |
| `DOC-010` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-011` | PASS | Doctor alert API returned seeded alert data. | Execution or observation documented above. |
| `DOC-012` | PASS | Substitution candidate workflow API test passed. | Execution or observation documented above. |
| `DOC-013` | PASS | Decision safety validation test passed. | Execution or observation documented above. |
| `DOC-014` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-015` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-016` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DOC-017` | PASS | Wrong-role endpoint requests were rejected. | Execution or observation documented above. |
| `PHA-001` | PASS | Pharmacy demo login passed. | Execution or observation documented above. |
| `PHA-002` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PHA-003` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PHA-004` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PHA-005` | PASS | Paginated pharmacy inventory loaded. | Execution or observation documented above. |
| `PHA-006` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PHA-007` | PASS | Stock quantity update API passed. | Execution or observation documented above. |
| `PHA-008` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PHA-009` | PASS | Negative quantity rejected with 422. | Execution or observation documented above. |
| `PHA-010` | PASS | Updated quantity reread successfully. | Execution or observation documented above. |
| `PHA-011` | PASS | Cross-pharmacy inventory value unchanged. | Execution or observation documented above. |
| `PHA-012` | PASS | Stock history returned the update. | Execution or observation documented above. |
| `PHA-013` | PASS | Quantity 17 produced available status. | Execution or observation documented above. |
| `PHA-014` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PHA-015` | NOT RUN | API rejects invalid stock values; browser form validation was not tested. | Not executed at UI/full database scan level. |
| `PHA-016` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PHA-017` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-001` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-002` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-003` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-004` | PASS | Anonymous Community post creation returned 401. | Execution or observation documented above. |
| `COM-005` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-006` | PASS | Integration test created English and unsupported-language reports. | Execution or observation documented above. |
| `COM-007` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-008` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-009` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-010` | PASS | New report was stored and returned. | Execution or observation documented above. |
| `COM-011` | PASS | Created report appeared in feed. | Execution or observation documented above. |
| `COM-012` | PASS | Created post was reread from API. | Execution or observation documented above. |
| `COM-013` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-014` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-015` | PASS | Community confirmation create/retrieve passed. | Execution or observation documented above. |
| `COM-016` | PASS | Duplicate confirmation returned 409. | Execution or observation documented above. |
| `COM-017` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-018` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-019` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `COM-020` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-001` | PASS | Used repository Python 3.14 ML environment to load and infer with local artifact. | Execution or observation documented above. |
| `AI-002` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-003` | PASS | Analyzer loaded local joblib artifact successfully. | Execution or observation documented above. |
| `AI-004` | PASS | Artifact file exists (9.6 MB). | Execution or observation documented above. |
| `AI-005` | PASS | Startup validation passed; model version mediradar-en-v2-word_char_tfidf_svm. | Execution or observation documented above. |
| `AI-006` | PASS | Artifact provides fitted predict_proba and finite probabilities. | Execution or observation documented above. |
| `AI-007` | PASS | A real Uvicorn startup loaded the NLP model once for the process; /health reported ready. | Observed in final test/build run. |
| `AI-008` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-009` | PASS | Model version was recorded in metadata and inference response. | Execution or observation documented above. |
| `AI-010` | PASS | English samples produced actual class predictions. | Execution or observation documented above. |
| `AI-011` | PASS | Observed classes were NEED, Available, NR. | Execution or observation documented above. |
| `AI-012` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-013` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-014` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-015` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-016` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-017` | PASS | English NEED, Available, NR samples inferred successfully. | Execution or observation documented above. |
| `AI-018` | PASS | French test cases returned unsupported_language. | Execution or observation documented above. |
| `AI-019` | PASS | Arabic/Derja cases returned unsupported_language. | Execution or observation documented above. |
| `AI-020` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-021` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-022` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-023` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-024` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-025` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-026` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-027` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-028` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-029` | PASS | Limitations documented in model card (English only, synthetic community data). | Execution or observation documented above. |
| `AI-030` | PASS | Model card states shadow-mode; no shortage alerts are triggered by classifier alone. | Execution or observation documented above. |
| `AI-031` | PASS | Community integration test created post and ran loaded analyzer. | Execution or observation documented above. |
| `AI-032` | PASS | Real inference executed on an English post. | Execution or observation documented above. |
| `AI-033` | PASS | Analysis was reread from the post response after creation. | Execution or observation documented above. |
| `AI-034` | PASS | Analysis returned for created post ID. | Execution or observation documented above. |
| `AI-035` | PASS | Persisted analysis status/model version returned. | Execution or observation documented above. |
| `AI-036` | PASS | Simulated model failure returned the created post with analysis status failed; the post and failure state were reread successfully. | Observed in final test/build run. |
| `AI-037` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-038` | PASS | Post detail API retrieved persisted analysis. | Execution or observation documented above. |
| `AI-039` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `AI-040` | PASS | The successful English Community API response and reread both retained isVerified=false. | Observed in final test/build run. |
| `RISK-001` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `RISK-002` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `RISK-003` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `RISK-004` | NOT RUN | Signal storage API was exercised, but all stored signal-to-medicine references were not audited. | Not executed at UI/full database scan level. |
| `RISK-005` | NOT RUN | Signal storage API was exercised, but all stored signal-to-region references were not audited. | Not executed at UI/full database scan level. |
| `RISK-006` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `RISK-007` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `RISK-008` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `RISK-009` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `RISK-010` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `RISK-011` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `RISK-012` | NOT IMPLEMENTED | Source inspection confirms this feature is currently a stub or outside implemented workflow; see QA_SUMMARY.md. | No execution evidence; status recorded explicitly. |
| `RISK-013` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `DB-001` | PASS | Read-only PostgreSQL connection reached configured Supabase database. | Execution or observation documented above. |
| `DB-002` | PASS | Alembic check returned No new upgrade operations detected. | Execution or observation documented above. |
| `DB-003` | NOT RUN | Foreign-key definitions were inspected; a full database orphan scan was not run. | Not executed at UI/full database scan level. |
| `DB-004` | PASS | Actual unique RxCUI and edge totals verified. | Execution or observation documented above. |
| `DB-005` | NOT RUN | Catalog identities were compared across roles; a full reference-integrity scan was not run. | Not executed at UI/full database scan level. |
| `DB-006` | PASS | Patient dashboard and ownership tests passed. | Execution or observation documented above. |
| `DB-007` | PASS | Pharmacy stock isolation test passed. | Execution or observation documented above. |
| `DB-008` | PASS | Community analysis was persisted and read back. | Execution or observation documented above. |
| `DB-009` | PASS | Alembic history is additive; no destructive migration added; schema check clean. | Execution or observation documented above. |
| `DB-010` | PASS | Secret fields absent from tested API responses. | Execution or observation documented above. |
| `DB-011` | PASS | Patient/doctor and pharmacy scoping tests passed. | Execution or observation documented above. |
| `DB-012` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `API-001` | PASS | Uvicorn started; GET /health returned HTTP 200 with status healthy and the model ready. | Observed in final test/build run. |
| `API-002` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `API-003` | PASS | Valid requests passed integration tests. | Execution or observation documented above. |
| `API-004` | PASS | Invalid registration and stock requests returned expected 4xx errors. | Execution or observation documented above. |
| `API-005` | PASS | Unauthorized requests returned 401/403. | Execution or observation documented above. |
| `API-006` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `API-007` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `API-008` | PASS | Offset pages returned bounded, non-overlapping doctor catalog results. | Execution or observation documented above. |
| `API-009` | PASS | Limits enforced by API and regression test. | Execution or observation documented above. |
| `API-010` | PASS | Mutation integration tests ran in outer rollback transactions. | Execution or observation documented above. |
| `API-011` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `API-012` | PASS | Tested responses omitted passwords and password hashes. | Execution or observation documented above. |
| `UI-001` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-002` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-003` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-004` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-005` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-006` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-007` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-008` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-009` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-010` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-011` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-012` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-013` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-014` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-015` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-016` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-017` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-018` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-019` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-020` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-021` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-022` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-023` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-024` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-025` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `UI-026` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `SEC-001` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-002` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-003` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-004` | PASS | Server-side role dependencies exercised by wrong-role API requests. | Execution or observation documented above. |
| `SEC-005` | PASS | Patient/doctor and pharmacy ownership boundaries tested. | Execution or observation documented above. |
| `SEC-006` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-007` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-008` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-009` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-010` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-011` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-012` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-013` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-014` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-015` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `SEC-016` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `E2E-001` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-002` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-003` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-004` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-005` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-006` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-007` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-008` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-009` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-010` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-011` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-012` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-013` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-014` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-015` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-016` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-017` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-018` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-019` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-020` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-021` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-022` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-023` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-024` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-025` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-026` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-027` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-028` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-029` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `E2E-030` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `PERF-001` | PASS | One catalog prefix-query latency was 111.79 ms for 20 rows; no percentile/load claim. | Execution or observation documented above. |
| `PERF-002` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PERF-003` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PERF-004` | PASS | Search pagination exercised through consecutive pages. | Execution or observation documented above. |
| `PERF-005` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PERF-006` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PERF-007` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PERF-008` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PERF-009` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `PERF-010` | NOT RUN | Not executed in this audit. No passing result is claimed. | No execution evidence; status recorded explicitly. |
| `ACC-001` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `ACC-002` | PASS | Same canonical RxCUI search set returned for all three roles. | Execution or observation documented above. |
| `ACC-003` | PASS | Imported database totals verified against source. | Execution or observation documented above. |
| `ACC-004` | PASS | Cross-role RxCUI sets matched. | Execution or observation documented above. |
| `ACC-005` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `ACC-006` | PASS | Community reporting API path passed. | Execution or observation documented above. |
| `ACC-007` | PASS | Community post creation invoked the English model. | Execution or observation documented above. |
| `ACC-008` | PASS | Analysis persisted and was reread. | Execution or observation documented above. |
| `ACC-009` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `ACC-010` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `ACC-011` | BLOCKED | Not run: no isolated browser-test database; existing Playwright suite leaves some demo activity records. | No execution evidence; status recorded explicitly. |
| `ACC-012` | PASS | Frontend lint, TypeScript and production build passed; final backend suite passed 19/19. | Observed in final test/build run. |
| `ACC-013` | PASS | Unimplemented functions and blocked E2E documented. | Execution or observation documented above. |
