# Medication Catalog Audit

## Import verification

- **Dataset:** RxNorm Current Prescribable Content from `C:\Users\21624\Downloads\RxNorm_full_prescribe_11022026`, release `2026-11-02`.
- **RRF sizes:** RXNCONSO 30,721,386 bytes; RXNREL 199,323,432 bytes; RXNSAT 284,405,614 bytes.
- **Import CLI:** completed twice successfully after fixing its module path.
- **Filtered source and database totals:** 50,525 concepts, 20,197 selectable products, 233,598 relationships. Counts matched after both imports.
- **Term types:** SCD 12,098; SBD 8,099; SCDC 10,186; SBDC 7,030; IN 5,886; PIN 1,961; MIN 961; BN 4,141; DF 120; DFG 43.
- **Duplicates:** 50,525 distinct RxCUIs for 50,525 concept rows; 233,598 unique relationship edges for 233,598 rows.
- **Product detail:** every one of the 20,197 imported product rows has dosage and form populated. Strength is sourced from RxNorm attributes/component relationships, not parsed from names.
- **Legacy data:** all 10 local MediRadar medicines remain and have no RxCUI.
- **Schema:** RxNorm tables exist under `doctor_data`; unique constraints, search indexes and migration metadata are aligned. `alembic check` is clean.

## Search access by role

- Shared endpoint: `GET /api/v1/medicines?q=<prefix>&limit=20`; patient, doctor, and pharmacist authenticated users can call it. Maximum `limit=100`.
- Doctor substitution search: `GET /api/v1/doctor/medicines?q=<prefix>&limit=20`; bounded, case-insensitive prefix matching, latest-release RxNorm results and local entries, with RxNorm identifiers returned.
- The integration test compared Metformin searches across all three roles and got identical canonical RxCUI sets. Consecutive doctor pages did not overlap.
- Pharmacy stock remains separate: a RxNorm product with no pharmacy row is returned with null stock/status until that pharmacy records stock. A rollback-wrapped integration test added a new RxNorm product to a pharmacy and reread its quantity and RxCUI.
- Patient treatment list is sourced from clinician prescriptions. Patients cannot add or stop tracked treatments through implemented APIs.
- One read-only PostgreSQL search query returned 20 rows in 111.79 ms. This is a spot sample only, not a p95/load test.

## Interpretation / limits

RxNorm is a US-oriented terminology catalog; it does not establish marketing in Tunisia, local availability, pharmacy stock, clinical suitability, or interchangeability. Stock is represented separately per pharmacy. Search supports case-insensitive prefixes, not arbitrary infix matches.
