# QA Test Plan

## Scope

Audit the current MediRadar repository across RxNorm import/catalog access, authentication, patient/doctor/pharmacy portals, Community posting and NLP, risk signals, API/database behavior, security, UI, and integration journeys. The required test inventory is based on the supplied QA brief and includes 308 numbered tests plus 13 acceptance checks.

## Environments

- Frontend: Next.js 16.4.6 / TypeScript; local build, lint, and type checking.
- Backend: FastAPI with Python 3.14 `.venv-ml` environment available; selected unit and PostgreSQL integration tests.
- Database: configured Supabase PostgreSQL. Mutating integration tests use the existing test harness's outer transaction and roll back after each test. RxNorm import is additive/upsert-based and was explicitly requested previously.
- RxNorm source: `C:\Users\21624\Downloads\RxNorm_full_prescribe_11022026`, release `2026-11-02`.
- Browser E2E: Playwright is configured against localhost, but it was not run against shared Supabase because the suite has retained demo side effects; an isolated browser database is not configured.

## Strategy

1. Inspect routes, services, models, migrations, import logic, role guards, tests, and model artifacts.
2. Parse the supplied RRF source using the project importer and compare filtered source counts to read-only database aggregates.
3. Execute the importer transactionally and repeat it to check idempotence.
4. Run model, parser, role/catalog, and transactional API tests; run frontend lint, TypeScript, and production build.
5. Mark UI/E2E checks blocked where safe isolated browser infrastructure is unavailable. Mark unimplemented risk/patient-treatment workflows explicitly.

## Roles

Patient, doctor, pharmacy (pharmacien), and unauthenticated user. Test accounts are fictional demo accounts.

## Dependencies and risks

The import and database tests require the configured Supabase connection. No patient-level data was queried during catalog verification. UI E2E scenarios are not safe to run on this shared database because some tests leave demonstration decisions/activity records. No external professional registry, live Tunisian availability source, or real-world labeled community dataset is configured.

## Acceptance criteria

The catalog acceptance criterion is met: 20,197 RxNorm-backed selectable products are present and searches return matching canonical RxCUIs for patient, doctor, and pharmacist. Overall release readiness is not claimed: browser journeys remain unrun and the shortage-risk engine and patient-managed treatment CRUD are not implemented.
