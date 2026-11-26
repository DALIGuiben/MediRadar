# RxNorm integration

MediRadar imports the November 2, 2026 RxNorm Current Prescribable Content (CPC) release from the supplied full-prescribe RRF package. RxNorm is a US normalized drug terminology; its CPC is intended to approximate products marketed in the United States. It does not establish Tunisian market availability, pharmacy stock, clinical suitability, or interchangeability.

## What is imported

The importer accepts active English atoms from the `RXNORM` source marked as CPC (`CVF=4096`). It retains `SCD` (semantic clinical drug) and `SBD` (semantic branded drug) as selectable finished products. `SCDC`/`SBDC` components, `IN`/`PIN`/`MIN` ingredients, brand names, and dose-form concepts are retained as supporting terminology. RxNorm relationships between included concepts are stored with their relation, source, and release. Ingredient and dose-form display fields are derived from these relationships; strength is taken from the explicit `RXN_STRENGTH` attribute. The importer does not infer therapeutic classes or parse strength from product-name text.

Existing MediRadar medicine records are preserved. RxNorm products are upserted by RxCUI into the existing medicine catalogue, and can then be used by the existing patient, community, and pharmacy flows. Only SCD/SBD products are selectable through the search API. Search is case-insensitive prefix search over product name and active ingredient, with a maximum page size of 100; the autocomplete requests 20 results.

## Apply the schema and import

From PowerShell, with the dataset extracted at the stated path:

```powershell
Set-Location "C:\Users\21624\OneDrive\Bureau\Info\MediRadar\backend"
uv run alembic upgrade head
uv run python scripts/import_rxnorm.py "C:\Users\21624\Downloads\RxNorm_full_prescribe_11022026" --release 2026-11-02
```

The directory may contain nested folders; the importer finds exactly one each of `RXNCONSO.RRF`, `RXNREL.RRF`, and `RXNSAT.RRF`. It processes database writes in batches of 1,000 in one transaction. Re-running the same release updates the RxNorm concept and medicine values without duplicating concepts/products/relationships or altering medicines that have no RxCUI. If an import fails, its transaction rolls back.

## Data model and API

- `doctor_data.rxnorm_concepts` stores RxCUI, preferred name, TTY, source, release, optional explicit strength, and whether the concept is selectable.
- `doctor_data.rxnorm_relationships` stores directed RxNorm edges among retained concepts.
- `doctor_data.medicines` has nullable RxCUI, TTY, source, and release fields. Existing medicine UUIDs remain the identifiers used by prescriptions, stock, and reports.
- `GET /api/v1/medicines?q=<prefix>&limit=20` searches existing local entries and the latest imported RxNorm release. Ingredient-only concepts are not returned as selectable medicines. Existing authenticated medicine detail and availability routes continue to use MediRadar medicine UUIDs.
- Pharmacy stock listing supports `q`, `offset`, and `limit` (1–100); exact stock updates continue to use the medicine UUID.

## Updating the release

Download and extract the new official RxNorm CPC release, apply any pending Alembic migrations, and run the importer with that release's ISO date. Search shows products from the newest imported release alongside existing local medicines. Older RxNorm terminology and relationship rows are retained for traceability; medicines are refreshed by RxCUI. Review any local customizations on RxNorm-linked medicine rows before importing a newer release, since imported product name, ingredient, strength, form, and release metadata are refreshed from source data.
