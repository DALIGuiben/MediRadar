# MediRadar AI module: community-post classifier

Classifies an English community post as `NEED` (shortage), `Available`, or `NR` (not relevant), with calibrated probabilities. The output feeds the community signal in `risk_signals/aggregation.py`, which never confirms a critical alert without an independent pharmacy or prescription signal.

**Current model: v2** (`model/mediradar_english_v2.joblib`, card in `model/MODEL_CARD_v2.md`)

| Test set | n | v1 accuracy | v2 accuracy |
|---|---:|---:|---:|
| Handwritten English posts (independent) | 120 | 55.8% | **88.3%** |
| Community posts, unseen templates and entities | 371 | 54.4% | 89.2% |
| CoViNAR tweets (real, held out) | 1,907 | 96.1% | 96.6% |

Full report: `report/index.html` (open in a browser). Raw metrics: `experiments/v2/metrics.json`.

## Reproduce

Use the backend's `uv` environment and the pinned ML requirements. Do not import from the old `.deps` directory: its incomplete `joblib` package directory shadows installed packages.

```powershell
Set-Location "C:\Users\21624\OneDrive\Bureau\Info\MediRadar\backend"
$env:UV_PROJECT_ENVIRONMENT = ".venv-ml"
uv venv --python 3.14 .venv-ml
uv sync --python 3.14
uv pip install --python .venv-ml\Scripts\python.exe -r aiModel\requirements-ml.txt
uv run --python .venv-ml\Scripts\python.exe --no-sync python aiModel\predict.py "Can't find insulin anywhere in Sfax"
uv run --python .venv-ml\Scripts\python.exe --no-sync python aiModel\train_v2.py                  # only when retraining is intended
uv run --python .venv-ml\Scripts\python.exe --no-sync python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The main app loads the classifier once at startup. Check `GET /health` for `communityNlp: "ready"`. Then publish a Community report in the Next.js app; each feed post shows the separate AI interpretation and its confidence/review state. The existing port-8001 service is diagnostic only; production Community inference runs inside the main FastAPI process.

Before starting the backend, apply database migrations with `uv run --python .venv-ml\Scripts\python.exe --no-sync alembic upgrade head`. The `.joblib` model files are intentionally excluded from Git; every deployment must place the trusted `mediradar_english_v2.joblib` and matching `metadata_v2.json` in `aiModel\model`. If the artifact is absent or invalid, health reports NLP as unavailable and community posts are still saved with a failed analysis state. Retraining is a recovery option only, using the checked-in training code and local source datasets; do not generate a substitute prediction.

The optional diagnostic API exposes `POST /predict {"text": ...}`, `POST /predict/batch {"texts": [...]}` (max 32), and `GET /health`. Run it from the backend directory with `uv run --python .venv-ml\Scripts\python.exe --no-sync python -m uvicorn aiModel.service.app:app --host 127.0.0.1 --port 8001` if needed. Posts with calibrated confidence below 0.6 are flagged for human review. Arabic, French, and detected Derja are marked unsupported; ambiguous-language posts are sent for review without an NLP label. Raw text is not logged.

## Files

| Path | Purpose |
|---|---|
| `data/CoViNAR_Dataset (1).xlsx` | 14,000 labeled tweets (public dataset, real) |
| `data/mediradar_english_synthetic.csv` | 4,581 generated English posts with template-level splits |
| `data/english_handwritten_test.csv` | 120 handwritten test posts; never used for training or tuning |
| `LABEL_POLICY.md` | label definitions and hard-case rules |
| `train.py`, `model/covinar_baseline.joblib` | v1 baseline (tweets only), kept for comparison |
| `train_v2.py`, `model/mediradar_english_v2.joblib` | current model |
| `analysis.md`, `decisions.md` | experiment history |

## Limits

English only; the evaluation sets are author-written rather than real user posts; NEED recall on unseen templates is 0.698. Next step: label real English MediRadar posts and re-evaluate before connecting predictions to aggregation.
