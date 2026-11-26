# MediRadar AI and shortage-risk processing

## Community analysis

New posts are stored before inference. The existing calibrated CoViNAR artifact is retained and used only for its documented English availability domain. Posts outside that domain are left for review unless the optional Groq path is enabled. Groq can extract a language, explicit intent, and medicine/region mentions; its output is schema-validated and never treated as clinical knowledge. Medicine and region mentions are linked only by exact catalogue/region name matches. Unresolved entities do not create shortage signals.

Groq is backend-only. Set `LLM_PROVIDER=groq`, `GROQ_API_KEY`, `LLM_MODEL`, and explicitly set `LLM_ENABLED=true` in `backend/.env` to enable it. It defaults to disabled because community posts can contain sensitive health information. Posts longer than 1,200 characters or matching email, Tunisian phone, or eight-digit national-ID patterns are not sent. Logs contain provider/model and token counts only; request text and response bodies are not logged. Requests time out, allow two concurrent inferences and at most 20 requests per minute per backend process, with at most one transient retry. If Groq is unavailable, posting continues and local NLP/review states remain usable. The HTTP JSON mode is validated again with Pydantic.

Groq API documentation: [Chat Completions API](https://console.groq.com/docs/api-reference), [Structured Outputs](https://console.groq.com/docs/structured-outputs).

## Deterministic shortage assessment

Run from `backend` with the configured backend Python environment:

```powershell
python run_risk_recalculation.py
```

Schedule this command using the host's existing scheduler (for Windows, Task Scheduler); it does not need the browser or an additional service. On Windows, from `backend`, apply the additive migration with `.\.venv-ml\Scripts\python.exe -m alembic upgrade head`. Each execution recalculates medicine/region pairs observed in real pharmacy stock, analyzed community reports, or prescriptions and upserts one latest row per pair in `doctor_data.shortage_risk_assessments`. A PostgreSQL advisory lock prevents overlapping runs. The row explicitly records `assessed` or `insufficient_data`, evidence counts, explanations, policy version, and calculation time. No stock row is interpreted as zero stock.

Policy `evidence-average-v1` uses weighted evidence components, defaulting to 50% stock, 25% community, and 25% prescription demand. Weights are renormalized across only the sufficiently observed components and configurable through `RISK_WEIGHT_STOCK`, `RISK_WEIGHT_COMMUNITY`, and `RISK_WEIGHT_DEMAND`.

- **Stock:** fraction of fresh reporting pharmacies declaring low stock or zero/out-of-stock; older stock snapshots are excluded after `RISK_STOCK_FRESHNESS_DAYS`. Current updates and stale-report counts are retained.
- **Community:** distinct credible authors reporting NEED, Available, plus independent confirmations and contradictory confirmations. Only visible, completed reports with local-model confidence of at least 0.60 or explicit moderator verification count; unreviewed Groq classifications are excluded. NEED requires at least `RISK_MINIMUM_COMMUNITY_REPORTS` distinct authors in the configured recent window.
- **Prescription demand:** positive growth between the latest and prior prescription-event windows, capped at 100; active and completed prescription records count as events, canceled records do not. Included only with at least `RISK_MINIMUM_DEMAND_RECORDS` recent records and a nonzero prior period. The configurable window is `RISK_PRESCRIPTION_WINDOW_DAYS`.

At least two evidence components are required. Scores below 35 are low, 35–64 moderate, 65–84 high, and 85–100 critical. High-or-critical results without enough fresh stock reporters become `candidate`; they do not notify. Activation requires at least two components and the configured minimum fresh stock reporters. Scores of 65 or higher create or reactivate one stable alert per medicine/region pair; recalculation updates it without duplicating it. An assessed score below 65 resolves an active generated alert; insufficient data does not resolve an alert. Notifications are sent only when an alert is created or reactivated. These thresholds are transparent operational heuristics for a PFA demonstration, not clinically validated predictions. An alert is an indicator to review, never proof of a shortage. `RISK_MINIMUM_*`, source windows, freshness and weights are configurable in `backend/.env`.

When explicitly enabled, Groq also receives only aggregate risk indicators to write role-specific French explanations. The structured evidence hash prevents regeneration when the evidence has not changed. The deterministic French calculation explanation remains available when Groq is disabled or fails.

Prescription counts describe recorded prescriptions, not dispensing or actual demand. They are assigned to the prescribing doctor's configured region because prescriptions do not carry a separate region. Community signals are based on completed NEED/Available analyses and require distinct authors; generated LLM labels need explicit review before they count. Stock uses the latest stored stock row per pharmacy/medicine because the existing inventory table is a current-state table.

## Substitution safety

RxNorm terminology does not establish therapeutic equivalence. The AI provider returns no candidates in the absence of a verified clinical reference source. Existing doctor-facing suggestions remain backed by their current application records and require doctor review; neither the LLM nor this shortage policy recommends treatment changes.

## Tests

Run pure policy and privacy-guard tests from `backend`:

```powershell
python -m unittest tests.test_ai_platform_policy
```

The database-backed risk job requires the additive Alembic migration and configured PostgreSQL database. Do not use fabricated community, pharmacy, or prescription records in the live database to demonstrate a shortage.
