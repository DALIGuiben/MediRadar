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
in the root README. Community classification remains in the API process; prescription OCR runs in its isolated local worker described below.
# Local prescription OCR and pharmacy discovery

The OCR worker is intentionally isolated from the API's Python 3.14 environment. It uses CPython 3.12, CPU PaddlePaddle 3.3.1, PaddleOCR 3.7.0 with PP-OCRv5 French mobile detector/recognizer models, and PyMuPDF 1.26.7. Uploaded PNG/JPEG/PDF content is streamed into bounded memory buffers; OCR images are not written to an upload folder and no OCR text is sent to Groq. Groq remains limited to its existing privacy-gated Community/risk use. OCR/catalog matches are suggestions and require patient selection. The Windows CPU predictor uses legacy IR (`enable_new_ir=false`) because Paddle's default PIR path failed on the synthetic inference smoke test. The mobile model recognized the synthetic text in 1.3 seconds after an 18.1-second cold model load on the test machine.

From `backend/`, create a local random worker token and set it as `OCR_WORKER_TOKEN` in `backend/.env` and in the worker process environment. Keep `.env` local. Then run:

```powershell
uv python install --install-dir .python-versions 3.12
uv sync --project ocr_worker --python .python-versions\cpython-3.12.15-windows-x86_64-none\python.exe --cache-dir "$env:TEMP\mediradar-ocr-cache" --link-mode copy
$env:OCR_WORKER_TOKEN = (Get-Content .env | Where-Object { $_ -match '^OCR_WORKER_TOKEN=' } | Select-Object -Last 1).Split('=',2)[1]
New-Item -ItemType Directory -Force .\ocr_worker\model_cache | Out-Null
$env:PADDLE_PDX_CACHE_HOME = (Resolve-Path .\ocr_worker\model_cache).Path
uv run --project ocr_worker --no-sync -- uvicorn main:app --app-dir ocr_worker --host 127.0.0.1 --port 8011
```

The first worker start downloads PaddleOCR model weights into the local model cache. Check readiness at `http://127.0.0.1:8011/health`; status becomes `ready` only after local model initialization. The API's authenticated `GET /api/v1/patient/ocr/health` reports worker readiness. After model download, inference is local and can run offline. Pillow validates actual image decoding and dimensions; PDFs are signature-checked, opened by PyMuPDF and rasterized in memory, limited to five pages/12 MiB by default. Increase/decrease limits only through the documented environment settings after reviewing resource capacity.

To run the synthetic HTTP smoke test without starting the API or connecting to the database, set the token as above and run from `backend/`:

```powershell
uv run --project ocr_worker --no-sync -- python ocr_worker\smoke_test.py
```

Apply the pharmacy coordinate migration with the normal Alembic deployment process. Pharmacy users can submit coordinates from the pharmacy device or enter them manually; submitted coordinates remain unverified until an operator verifies them. No address is geocoded. Unverified pharmacies have no map marker/distance. Patient GPS is requested only after a click and is sent only with that search. Manual region search returns no fabricated distance. Distances use Haversine straight-line kilometers; directions open OpenStreetMap. Fresh stock is defined as updated within `PHARMACY_STOCK_FRESHNESS_HOURS` (48 by default); stale and unreported inventory are distinct. The whole-prescription recommendation uses exact medicine IDs and a bounded set-cover dynamic program (up to ten medicines); it never substitutes products.

Known limitations: the OCR model is configured for printed French text; handwriting and Arabic are not claimed as supported. Matching is deliberately exact name mention only, with manual catalogue lookup for unresolved lines. Map display is an OpenStreetMap directions link rather than an embedded tile map; pharmacy availability is only as current as pharmacy-submitted stock. The schema does not currently provide an operator verification UI, so newly entered locations need an authorized database/admin workflow before distance ranking.
