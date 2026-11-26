# MediRadar backend

See the [project setup guide](../README.md) for configuration, migration, seed,
demo accounts, launch commands, and verification.

Alembic owns the `doctor_data` schema. Its first migration creates the original
14 doctor-data tables; the second adds authentication, pharmacy stock/history,
prescriptions/items, notifications, and substitution decisions. Existing demo
records and the legacy public `medication` table are preserved. Startup does
not create or seed tables. All new tables enable RLS; only the backend database
connection accesses them. The public Supabase browser API is not used.

All `/api/v1` business endpoints require a session and the relevant role.
See `/docs` for request/response schemas. Doctor queries are scoped to the
authenticated doctor's patients and followed regions; pharmacies only modify
their own stock; patients only read their own treatments and notifications.
The central medicine catalogue is available to all authenticated roles.

The original demo provided ages without birth dates. Its fictional January 1
birth dates reproduce those ages in 2026; new accounts may omit birth date.
UUID primary keys remain internal, while stable unique codes preserve existing
doctor links. Database update triggers maintain timestamps for direct SQL edits.

AI interfaces and the transactional signal/risk ingestion methods are documented
in the root README. No model runs in this application.
