# QA delta — early-warning platform

This report records checks performed for the risk/LLM implementation in this change. It does not replace the earlier baseline in `QA_SUMMARY.md`.

| Category | Passed | Failed | Blocked | Not implemented / not verified |
|---|---:|---:|---:|---|
| Authentication | 0 new checks | 0 | 0 | Existing baseline only; not rerun |
| Medication catalog | 0 new checks | 0 | 0 | Existing RxNorm baseline only; not rerun |
| Community + NLP | 4 unit checks | 0 | 0 | Groq live call not made; configuration is privacy-disabled by default |
| Shortage detection | 3 policy/query checks | 0 | 1 integration suite | Historical-outcome calibration is unavailable |
| Alerts | 0 integration checks | 0 | 1 database-backed verification | Live alert lifecycle not exercised |
| LLM | 2 privacy/schema checks | 0 | 1 live provider verification | Real Groq response not exercised |
| Patient | 0 new checks | 0 | 0 | Not rerun |
| Doctor | Frontend lint/type/build passed | 0 | 1 API/database verification | Not browser-tested |
| Pharmacy | 0 new checks | 0 | 1 API/database verification | Not rerun |
| End-to-end | 0 | 0 | 1 | Requires reachable isolated PostgreSQL and browser scenario |

## Evidence

- Backend syntax/import checks passed with `backend/.venv-ml/Scripts/python.exe -B -m compileall`.
- Ten isolated unit tests passed: three risk policy/query tests, two language tests, and five privacy/LLM-contract tests. PostgreSQL aggregation and upsert queries compiled with the PostgreSQL dialect; no live rows were inserted.
- `alembic upgrade head --sql` generated the complete migration SQL successfully. The additive live migration `d716f3a902bc` was not applied.
- Frontend `npm.cmd run lint`, `npx.cmd tsc --noEmit`, and `npm.cmd run build` passed, including the updated doctor alert detail page.
- The 14-test PostgreSQL API suite could not connect: Windows returned `PermissionError [WinError 5]` while opening the configured database socket. These checks are blocked, not recorded as application failures.
- No Groq request was made. `LLM_ENABLED` defaults to false; API behavior was checked without network access.

## Verification still required

1. Apply the additive Alembic migration to the intended PostgreSQL database.
2. Run the transactional backend API suite against an isolated reachable test database.
3. If the owner enables external processing, verify Groq with a synthetic, non-identifying post and confirm structured extraction and fallback behavior.
4. Run the doctor/pharmacist/patient alert journeys in a browser against the migrated test database.

The score policy is a transparent heuristic and has not been calibrated against real shortage outcomes. It must not be presented as a probability or as official shortage confirmation.
