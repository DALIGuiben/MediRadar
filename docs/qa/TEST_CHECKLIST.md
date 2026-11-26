# QA Test Checklist

| ID | Feature / test | Status |
|---|---|---|
| `MED-001` | — Verify that the RxNorm import was actually executed. | PASS |
| `MED-002` | — Verify the import connects to the intended Supabase PostgreSQL database. | PASS |
| `MED-003` | — Verify medication records exist in PostgreSQL. | PASS |
| `MED-004` | — Count imported medication records. | PASS |
| `MED-005` | — Compare database record counts with the filtered import source. | PASS |
| `MED-006` | — Check for duplicate RxCUIs within the relevant catalog representation. | PASS |
| `MED-007` | — Verify unique constraints and appropriate indexes. | PASS |
| `MED-008` | — Verify medication names are correctly stored. | PASS |
| `MED-009` | — Verify clinical drug concepts (SCD). | PASS |
| `MED-010` | — Verify branded drug concepts (SBD). | PASS |
| `MED-011` | — Verify ingredient terminology is stored or referenced appropriately. | PASS |
| `MED-012` | — Verify strengths and pharmaceutical forms are handled correctly when available. | PASS |
| `MED-013` | — Verify the import did not overwrite existing local medications. | PASS |
| `MED-014` | — Verify the import is idempotent. | PASS |
| `MED-015` | — Verify the catalog does not falsely indicate Tunisian market availability. | NOT RUN |
| `MED-016` | — Verify catalog search uses pagination or sensible limits. | PASS |
| `MED-017` | — Verify case-insensitive medication search. | PASS |
| `MED-018` | — Verify partial-name search. | PASS |
| `MED-019` | — Verify empty and invalid search inputs. | PASS |
| `MED-020` | — Verify medication search latency on the imported dataset. | PASS |
| `DOC-MED-001` | — Log in as a doctor. | PASS |
| `DOC-MED-002` | — Open every medication-related doctor workflow. | NOT RUN |
| `DOC-MED-003` | — Verify medication autocomplete retrieves real RxNorm-backed records. | NOT RUN |
| `DOC-MED-004` | — Search for generic medications. | PASS |
| `DOC-MED-005` | — Search for branded medications. | NOT RUN |
| `DOC-MED-006` | — Verify medication details are displayed accurately. | NOT RUN |
| `DOC-MED-007` | — Verify the doctor can select a medication. | NOT RUN |
| `DOC-MED-008` | — Verify selected medication IDs are saved correctly. | NOT RUN |
| `DOC-MED-009` | — Reload the page and verify medication references persist. | NOT RUN |
| `DOC-MED-010` | — Verify the doctor can access the required medication catalog without accessing private data belonging to other users. | NOT RUN |
| `PHA-MED-001` | — Log in as a pharmacist. | PASS |
| `PHA-MED-002` | — Open inventory management. | PASS |
| `PHA-MED-003` | — Verify medication search uses the real imported catalog. | PASS |
| `PHA-MED-004` | — Verify generic-name search. | PASS |
| `PHA-MED-005` | — Verify brand-name search. | NOT RUN |
| `PHA-MED-006` | — Add a medication to pharmacy inventory. | PASS |
| `PHA-MED-007` | — Verify the stock record references the correct medication ID. | PASS |
| `PHA-MED-008` | — Update medication stock. | PASS |
| `PHA-MED-009` | — Verify stock values persist after refresh. | PASS |
| `PHA-MED-010` | — Verify one pharmacy cannot modify another pharmacy's inventory. | PASS |
| `PHA-MED-011` | — Verify a medication existing in RxNorm is not automatically marked as stocked. | PASS |
| `PHA-MED-012` | — Verify stock is associated with the correct pharmacy and product formulation. | PASS |
| `PAT-MED-001` | — Log in as a patient. | PASS |
| `PAT-MED-002` | — Open treatment management. | NOT RUN |
| `PAT-MED-003` | — Verify treatment search uses the imported catalog. | PASS |
| `PAT-MED-004` | — Select a medication. | NOT RUN |
| `PAT-MED-005` | — Add the medication to the patient's tracked treatments. | NOT IMPLEMENTED |
| `PAT-MED-006` | — Verify persistence after refresh. | NOT RUN |
| `PAT-MED-007` | — Verify medications can be searched from Community reporting. | NOT RUN |
| `PAT-MED-008` | — Verify a patient cannot change official prescriptions. | NOT RUN |
| `PAT-MED-009` | — Verify a patient cannot modify pharmacy stock. | PASS |
| `AUTH-001` | — Register a new patient. | PASS |
| `AUTH-002` | — Verify the database user is created. | PASS |
| `AUTH-003` | — Verify the patient profile is created. | PASS |
| `AUTH-004` | — Verify the role is correctly assigned. | PASS |
| `AUTH-005` | — Prevent duplicate email registration. | PASS |
| `AUTH-006` | — Validate required fields. | NOT RUN |
| `AUTH-007` | — Validate password requirements. | NOT RUN |
| `AUTH-008` | — Verify password hashing. | NOT RUN |
| `AUTH-009` | — Verify error messages are understandable. | NOT RUN |
| `AUTH-010` | — Verify no secrets appear in responses or logs. | PASS |
| `AUTH-011` | — Login with valid credentials. | PASS |
| `AUTH-012` | — Reject invalid credentials. | PASS |
| `AUTH-013` | — Verify role-based redirects. | NOT RUN |
| `AUTH-014` | — Verify access-token expiration and handling. | NOT RUN |
| `AUTH-015` | — Verify logout invalidates the application session appropriately. | PASS |
| `AUTH-016` | — Verify protected routes reject unauthenticated access. | PASS |
| `AUTH-017` | — Verify a patient cannot access doctor-only endpoints. | PASS |
| `AUTH-018` | — Verify a patient cannot access pharmacy-only endpoints. | PASS |
| `AUTH-019` | — Verify doctor/pharmacy cross-role access restrictions. | PASS |
| `AUTH-020` | — Verify session behavior after page refresh. | NOT RUN |
| `PAT-001` | — Newly registered patient can open the dashboard. | PASS |
| `PAT-002` | — Dashboard loads without errors. | PASS |
| `PAT-003` | — New-account onboarding is displayed when appropriate. | NOT RUN |
| `PAT-004` | — No fake treatments or alerts appear. | PASS |
| `PAT-005` | — All dashboard navigation actions work. | NOT RUN |
| `PAT-006` | — Profile completion works. | NOT RUN |
| `PAT-007` | — Dashboard adapts when treatments exist. | PASS |
| `PAT-008` | — Real database values appear. | PASS |
| `PAT-009` | — API failure produces a useful error state. | NOT RUN |
| `PAT-010` | — Loading states render correctly. | NOT RUN |
| `PAT-011` | — Patient can search medications. | NOT RUN |
| `PAT-012` | — Patient can add a tracked treatment where supported. | NOT IMPLEMENTED |
| `PAT-013` | — Duplicate entries are prevented or handled. | NOT RUN |
| `PAT-014` | — Patient can view tracked treatments. | PASS |
| `PAT-015` | — Patient can stop tracking a medication. | NOT IMPLEMENTED |
| `PAT-016` | — Patient sees only their own private treatment records. | NOT RUN |
| `PAT-017` | — Treatment changes persist. | NOT RUN |
| `PAT-018` | — Missing medication data is handled correctly. | NOT RUN |
| `PAT-019` | — Patient can open the alerts page. | NOT RUN |
| `PAT-020` | — Relevant alerts are displayed. | NOT RUN |
| `PAT-021` | — Unrelated alerts are not presented as personal alerts. | NOT RUN |
| `PAT-022` | — Alert severity is displayed consistently. | NOT RUN |
| `PAT-023` | — Empty states are informative. | NOT RUN |
| `PAT-024` | — Alerts do not encourage self-medication or unsafe substitution. | NOT RUN |
| `DOC-001` | — Doctor can log in. | PASS |
| `DOC-002` | — Doctor dashboard loads. | PASS |
| `DOC-003` | — Navigation links work. | NOT RUN |
| `DOC-004` | — Medication search works. | PASS |
| `DOC-005` | — Prescription creation works where implemented. | NOT IMPLEMENTED |
| `DOC-006` | — Prescription references valid medication records. | NOT IMPLEMENTED |
| `DOC-007` | — Prescription data persists. | NOT IMPLEMENTED |
| `DOC-008` | — Doctor can view permitted patient records. | PASS |
| `DOC-009` | — Doctor cannot access unauthorized patient records. | PASS |
| `DOC-010` | — Medicine availability information is accurately labeled. | NOT RUN |
| `DOC-011` | — Shortage alerts are displayed if implemented. | PASS |
| `DOC-012` | — Doctor can review alternatives if that feature exists. | PASS |
| `DOC-013` | — No automatic substitution is presented as approved medical advice. | PASS |
| `DOC-014` | — Error, loading and empty states work. | NOT RUN |
| `DOC-015` | — Doctor UI is responsive. | NOT RUN |
| `DOC-016` | — Forms validate incorrect inputs. | NOT RUN |
| `DOC-017` | — Prescription workflows cannot be executed by patients or pharmacies without authorization. | PASS |
| `PHA-001` | — Pharmacist can log in. | PASS |
| `PHA-002` | — Pharmacy dashboard loads. | NOT RUN |
| `PHA-003` | — Navigation links work. | NOT RUN |
| `PHA-004` | — Medication catalog search works. | NOT RUN |
| `PHA-005` | — Inventory list loads from the database. | PASS |
| `PHA-006` | — Pharmacist can add inventory records. | NOT RUN |
| `PHA-007` | — Pharmacist can update quantities. | PASS |
| `PHA-008` | — Zero-stock medications are handled. | NOT RUN |
| `PHA-009` | — Negative stock values are rejected unless explicitly supported by business rules. | PASS |
| `PHA-010` | — Pharmacy inventory updates persist. | PASS |
| `PHA-011` | — Unauthorized inventory modification is blocked. | PASS |
| `PHA-012` | — Stock history or events work if implemented. | PASS |
| `PHA-013` | — Shortage status is calculated or displayed consistently. | PASS |
| `PHA-014` | — Inventory changes do not alter the global medication catalog. | NOT RUN |
| `PHA-015` | — Forms handle invalid data. | NOT RUN |
| `PHA-016` | — Dashboard loading and errors are handled. | NOT RUN |
| `PHA-017` | — Mobile responsiveness is acceptable. | NOT RUN |
| `COM-001` | — Patient can see the Community navigation item. | NOT RUN |
| `COM-002` | — Newly registered patient can access Community. | NOT RUN |
| `COM-003` | — Community route loads. | NOT RUN |
| `COM-004` | — Authorized access is enforced correctly. | PASS |
| `COM-005` | — Community works on mobile. | NOT RUN |
| `COM-006` | — Patient can create a report. | PASS |
| `COM-007` | — Medication selector uses the RxNorm-backed catalog. | NOT RUN |
| `COM-008` | — Region selector works. | NOT RUN |
| `COM-009` | — Required-field validation works. | NOT RUN |
| `COM-010` | — Report is stored in PostgreSQL. | PASS |
| `COM-011` | — Report appears in the feed. | PASS |
| `COM-012` | — Refresh does not remove reports. | PASS |
| `COM-013` | — Filters work. | NOT RUN |
| `COM-014` | — Search works. | NOT RUN |
| `COM-015` | — Report confirmations work if implemented. | PASS |
| `COM-016` | — Duplicate confirmations are prevented. | PASS |
| `COM-017` | — One user cannot modify another user's reports without permission. | NOT RUN |
| `COM-018` | — Empty feed is handled correctly. | NOT RUN |
| `COM-019` | — Community errors are displayed clearly. | NOT RUN |
| `COM-020` | — Public reports do not reveal private medical records. | NOT RUN |
| `AI-001` | — Correct Python environment is used. | PASS |
| `AI-002` | — Required dependencies are installed. | NOT RUN |
| `AI-003` | — `joblib.load` works. | PASS |
| `AI-004` | — Model artifact exists. | PASS |
| `AI-005` | — Model loads without errors. | PASS |
| `AI-006` | — Fitted preprocessing is included or correctly loaded. | PASS |
| `AI-007` | — Model loads once per backend worker. | PASS |
| `AI-008` | — Model startup errors are handled. | NOT RUN |
| `AI-009` | — Model version is recorded. | PASS |
| `AI-010` | — Inference returns a valid class. | PASS |
| `AI-011` | — Valid classes are `NEED`, `Available`, `NR`. | PASS |
| `AI-012` | — Empty text is handled. | NOT RUN |
| `AI-013` | — Long input is handled. | NOT RUN |
| `AI-014` | — Special characters do not crash inference. | NOT RUN |
| `AI-015` | — Repeated inference is deterministic for the same model. | NOT RUN |
| `AI-016` | — Inference does not invent probability scores. | NOT RUN |
| `AI-017` | — English examples are tested. | PASS |
| `AI-018` | — French examples are evaluated separately. | PASS |
| `AI-019` | — Arabic/Derja limitations are handled appropriately. | PASS |
| `AI-020` | — Inference latency is measured. | NOT RUN |
| `AI-021` | — Evaluate on held-out labeled test data. | NOT RUN |
| `AI-022` | — Calculate accuracy. | NOT RUN |
| `AI-023` | — Calculate macro F1. | NOT RUN |
| `AI-024` | — Calculate precision per class. | NOT RUN |
| `AI-025` | — Calculate recall per class. | NOT RUN |
| `AI-026` | — Generate a confusion matrix. | NOT RUN |
| `AI-027` | — Check for training/test leakage. | NOT RUN |
| `AI-028` | — Identify common classification errors. | NOT RUN |
| `AI-029` | — Document domain limitations. | PASS |
| `AI-030` | — Do not interpret NEED as a confirmed drug shortage. | PASS |
| `AI-031` | — Creating a Community post triggers analysis. | PASS |
| `AI-032` | — Actual inference is executed. | PASS |
| `AI-033` | — Analysis result is saved in PostgreSQL. | PASS |
| `AI-034` | — Correct post ID is associated with analysis. | PASS |
| `AI-035` | — Analysis status is persisted. | PASS |
| `AI-036` | — Inference failure does not delete the post. | PASS |
| `AI-037` | — Duplicate processing is prevented. | NOT RUN |
| `AI-038` | — Model predictions can be retrieved by the application. | PASS |
| `AI-039` | — UI distinguishes user reports from AI analysis. | NOT RUN |
| `AI-040` | — API responses do not falsely claim that a shortage is verified. | PASS |
| `RISK-001` | — Pharmacy inventory can provide stock signals. | NOT RUN |
| `RISK-002` | — Prescription events can provide demand signals where available. | NOT IMPLEMENTED |
| `RISK-003` | — Community classifications can provide candidate signals. | NOT IMPLEMENTED |
| `RISK-004` | — Signals reference the correct medication. | NOT RUN |
| `RISK-005` | — Signals reference the correct region. | NOT RUN |
| `RISK-006` | — Duplicate or repeated reports are handled. | NOT RUN |
| `RISK-007` | — Signal timestamps are preserved. | NOT RUN |
| `RISK-008` | — Missing data is not interpreted as zero shortage risk. | NOT IMPLEMENTED |
| `RISK-009` | — Risk calculations are reproducible. | NOT IMPLEMENTED |
| `RISK-010` | — Risk scores are not represented as clinical probabilities without validation. | NOT IMPLEMENTED |
| `RISK-011` | — Multiple-source confirmation rules are respected. | NOT IMPLEMENTED |
| `RISK-012` | — Alert creation is audited where implemented. | NOT IMPLEMENTED |
| `RISK-013` | — Alerts reference real underlying evidence. | NOT RUN |
| `DB-001` | — Correct database connection is configured. | PASS |
| `DB-002` | — Alembic migrations are synchronized. | PASS |
| `DB-003` | — Foreign keys are valid. | NOT RUN |
| `DB-004` | — Unique constraints work. | PASS |
| `DB-005` | — Medication references are consistent. | NOT RUN |
| `DB-006` | — Patient relationships are consistent. | PASS |
| `DB-007` | — Pharmacy inventory relationships are consistent. | PASS |
| `DB-008` | — Community analysis relationships are consistent. | PASS |
| `DB-009` | — No unintended destructive migration exists. | PASS |
| `DB-010` | — Sensitive fields are protected. | PASS |
| `DB-011` | — Data access is properly scoped by role and ownership. | PASS |
| `DB-012` | — Database errors are handled safely. | NOT RUN |
| `API-001` | — FastAPI application starts successfully. | PASS |
| `API-002` | — OpenAPI routes reflect the implemented APIs. | NOT RUN |
| `API-003` | — Valid requests return expected responses. | PASS |
| `API-004` | — Invalid input produces appropriate 4xx errors. | PASS |
| `API-005` | — Unauthorized requests return appropriate errors. | PASS |
| `API-006` | — Unexpected failures do not expose tracebacks to clients. | NOT RUN |
| `API-007` | — Request/response schemas match frontend expectations. | NOT RUN |
| `API-008` | — Pagination works. | PASS |
| `API-009` | — Search endpoints use limits. | PASS |
| `API-010` | — Relevant database operations are transactional. | PASS |
| `API-011` | — CORS configuration is appropriate. | NOT RUN |
| `API-012` | — No secrets are exposed in public API responses. | PASS |
| `UI-001` | — All major routes load. | BLOCKED |
| `UI-002` | — Navigation links work. | BLOCKED |
| `UI-003` | — Forms validate inputs. | BLOCKED |
| `UI-004` | — Data is not hardcoded where a real API is available. | BLOCKED |
| `UI-005` | — API errors are displayed. | BLOCKED |
| `UI-006` | — Loading states are present. | BLOCKED |
| `UI-007` | — Empty states are useful. | BLOCKED |
| `UI-008` | — Buttons perform their intended actions. | BLOCKED |
| `UI-009` | — Successful updates appear without stale data. | BLOCKED |
| `UI-010` | — No dead-end pages exist. | BLOCKED |
| `UI-011` | — Patient dashboard has a polished layout. | BLOCKED |
| `UI-012` | — Doctor dashboard is visually consistent. | BLOCKED |
| `UI-013` | — Pharmacy dashboard is visually consistent. | BLOCKED |
| `UI-014` | — Typography is readable. | BLOCKED |
| `UI-015` | — Colors are consistent with MediRadar branding. | BLOCKED |
| `UI-016` | — Important actions are visually prominent. | BLOCKED |
| `UI-017` | — Cards do not contain unnecessary empty space. | BLOCKED |
| `UI-018` | — Mobile navigation works. | BLOCKED |
| `UI-019` | — No horizontal overflow on mobile. | BLOCKED |
| `UI-020` | — Tables and forms work on small screens. | BLOCKED |
| `UI-021` | — Keyboard navigation works. | BLOCKED |
| `UI-022` | — Visible focus indicators exist. | BLOCKED |
| `UI-023` | — Contrast is sufficient. | BLOCKED |
| `UI-024` | — Layout behaves correctly at common viewport sizes. | BLOCKED |
| `UI-025` | — No obvious browser console errors. | BLOCKED |
| `UI-026` | — Empty accounts have helpful onboarding states. | BLOCKED |
| `SEC-001` | — Patient-to-patient data isolation. | NOT RUN |
| `SEC-002` | — Pharmacy-to-pharmacy inventory isolation. | NOT RUN |
| `SEC-003` | — Doctor access is restricted to authorized records. | NOT RUN |
| `SEC-004` | — API authorization is enforced server-side. | PASS |
| `SEC-005` | — Object-level authorization is enforced. | PASS |
| `SEC-006` | — SQL injection protection. | NOT RUN |
| `SEC-007` | — XSS protection. | NOT RUN |
| `SEC-008` | — Input validation. | NOT RUN |
| `SEC-009` | — Secure authentication token handling. | NOT RUN |
| `SEC-010` | — No secrets committed to the repository. | NOT RUN |
| `SEC-011` | — Sensitive information is not logged unnecessarily. | NOT RUN |
| `SEC-012` | — Public Community content excludes private medical information. | NOT RUN |
| `SEC-013` | — Role restrictions cannot be bypassed by manipulating frontend routes. | NOT RUN |
| `SEC-014` | — AI model artifacts come from trusted sources. | NOT RUN |
| `SEC-015` | — Diagnostic endpoints do not expose sensitive internals. | NOT RUN |
| `SEC-016` | — Database privilege configuration follows least privilege. | NOT RUN |
| `E2E-001` | — Register patient. | BLOCKED |
| `E2E-002` | — Login. | BLOCKED |
| `E2E-003` | — Complete profile. | BLOCKED |
| `E2E-004` | — Search RxNorm medication. | BLOCKED |
| `E2E-005` | — Add tracked medication. | BLOCKED |
| `E2E-006` | — Open Community. | BLOCKED |
| `E2E-007` | — Publish report. | BLOCKED |
| `E2E-008` | — Verify NLP analysis. | BLOCKED |
| `E2E-009` | — Verify persistence after refresh. | BLOCKED |
| `E2E-010` | — Logout. | BLOCKED |
| `E2E-011` | — Login as doctor. | BLOCKED |
| `E2E-012` | — Search medication. | BLOCKED |
| `E2E-013` | — Select valid RxNorm-backed medication. | BLOCKED |
| `E2E-014` | — Create prescription where supported. | BLOCKED |
| `E2E-015` | — Verify saved prescription. | BLOCKED |
| `E2E-016` | — Review related alerts if available. | BLOCKED |
| `E2E-017` | — Login as pharmacist. | BLOCKED |
| `E2E-018` | — Search medication. | BLOCKED |
| `E2E-019` | — Add medication to inventory. | BLOCKED |
| `E2E-020` | — Update quantity. | BLOCKED |
| `E2E-021` | — Verify persistence. | BLOCKED |
| `E2E-022` | — Verify unrelated pharmacy stock remains unchanged. | BLOCKED |
| `E2E-023` | — Doctor can search a given medication. | BLOCKED |
| `E2E-024` | — Pharmacist can search the same medication. | BLOCKED |
| `E2E-025` | — Patient can search the same medication. | BLOCKED |
| `E2E-026` | — All roles resolve it to the same canonical medication reference where appropriate. | BLOCKED |
| `E2E-027` | — Different product strengths and formulations are not incorrectly merged. | BLOCKED |
| `E2E-028` | — Existing local medications remain accessible. | BLOCKED |
| `E2E-029` | — Pharmacy stock is not confused with medication catalog membership. | BLOCKED |
| `E2E-030` | — Community reports associate the correct medication ID. | BLOCKED |
| `PERF-001` | — Measure medication-search latency. | PASS |
| `PERF-002` | — Measure Community feed latency. | NOT RUN |
| `PERF-003` | — Measure AI inference latency. | NOT RUN |
| `PERF-004` | — Verify pagination on large tables. | PASS |
| `PERF-005` | — Verify repeated searches do not overload the database. | NOT RUN |
| `PERF-006` | — Verify backend handles unavailable AI model safely. | NOT RUN |
| `PERF-007` | — Verify unavailable database produces controlled failures. | NOT RUN |
| `PERF-008` | — Check for unnecessary repeated API requests. | NOT RUN |
| `PERF-009` | — Check for memory-heavy startup behavior. | NOT RUN |
| `PERF-010` | — Confirm the RxNorm dataset is not loaded into frontend bundles. | NOT RUN |
| `ACC-001` | All three roles can access their required features. | BLOCKED |
| `ACC-002` | All roles can search the shared medication catalog. | PASS |
| `ACC-003` | RxNorm import is confirmed in the actual database. | PASS |
| `ACC-004` | Medication references remain consistent across workflows. | PASS |
| `ACC-005` | New patient registration and onboarding work. | BLOCKED |
| `ACC-006` | Community reporting works. | PASS |
| `ACC-007` | AI inference is connected to Community posts. | PASS |
| `ACC-008` | Classification results persist. | PASS |
| `ACC-009` | No critical authorization vulnerabilities remain. | BLOCKED |
| `ACC-010` | No critical data-integrity defects remain. | BLOCKED |
| `ACC-011` | Implemented core workflows pass end-to-end tests. | BLOCKED |
| `ACC-012` | Frontend and backend builds/tests pass. | PASS |
| `ACC-013` | Remaining limitations are documented. | PASS |
