"""Trusted, in-process inference for English community reports."""

from __future__ import annotations

import json
import math
import os
import re
from pathlib import Path
from typing import Literal, TypedDict

LABELS = {"NEED", "Available", "NR"}
REVIEW_THRESHOLD = 0.60
BACKEND_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = (BACKEND_ROOT / "aiModel" / "model").resolve()


class AnalysisResult(TypedDict):
    label: str | None
    confidence: float | None
    model_version: str | None
    status: Literal["completed", "requires_review", "unsupported_language", "failed"]
    error_code: str | None


class CommunityPostAnalyzer:
    """Loads one trusted calibrated classifier per process and reuses it."""

    def __init__(self) -> None:
        model_path = Path(os.getenv("MEDIRADAR_NLP_MODEL_PATH", MODEL_DIR / "mediradar_english_v2.joblib"))
        metadata_path = Path(os.getenv("MEDIRADAR_NLP_METADATA_PATH", MODEL_DIR / "metadata_v2.json"))
        self.model_path = model_path.resolve()
        self.metadata_path = metadata_path.resolve()
        self._model = None
        self._metadata: dict | None = None
        self._load_error: str | None = None
        self._config_error: str | None = None

        # Prevent configuration from pointing joblib at an untrusted upload or arbitrary file.
        for configured in (self.model_path, self.metadata_path):
            if not configured.is_relative_to(MODEL_DIR):
                self._config_error = "NLP artifacts must be stored inside backend/aiModel/model."

    @property
    def ready(self) -> bool:
        return self._model is not None

    @property
    def model_version(self) -> str | None:
        return self._metadata.get("model_version") if self._metadata else None

    @property
    def load_error(self) -> str | None:
        return self._load_error

    def mark_unavailable(self, error: Exception) -> None:
        """Record only the exception type; never include report text in logs/state."""
        self._load_error = type(error).__name__

    def load(self) -> None:
        """Load and validate the artifact. Call once during FastAPI lifespan."""
        if self._config_error:
            raise ValueError(self._config_error)
        import joblib
        import sklearn

        metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))
        if metadata.get("labels") != ["NEED", "Available", "NR"]:
            raise ValueError("The NLP artifact metadata has an unexpected label set.")
        if metadata.get("language") != "en":
            raise ValueError("Only the documented English NLP artifact is supported.")
        if sklearn.__version__ != "1.9.1":
            raise RuntimeError(f"Expected scikit-learn 1.9.1, found {sklearn.__version__}.")

        model = joblib.load(self.model_path)
        classes = set(str(label) for label in model.classes_)
        if classes != LABELS or not callable(getattr(model, "predict_proba", None)):
            raise ValueError("The NLP artifact must expose calibrated probabilities for all expected labels.")
        probabilities = model.predict_proba(["I cannot find this medicine at the pharmacy"])
        if len(probabilities) != 1 or not all(math.isfinite(float(value)) for value in probabilities[0]):
            raise ValueError("The NLP artifact failed its startup prediction check.")

        self._model = model
        self._metadata = metadata
        self._load_error = None

    @staticmethod
    def language_status(text: str) -> Literal["supported", "unsupported", "uncertain"]:
        if re.search(r"[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff]", text):
            return "unsupported"
        lowered = text.casefold()
        if re.search(r"\b(?:ma3andich|ma3and|ma3ndich|mal9itch|mal9it|nal9ach|winou)\b", lowered):
            return "unsupported"
        tokens = set(re.findall(r"[a-zA-Z']+", text.casefold()))
        french = {
            "pas", "plus", "avec", "sans", "pour", "dans", "une", "des", "les", "est", "sont",
            "trouvé", "trouve", "médicament", "medicament", "pharmacie", "disponible", "rupture",
            "manque", "besoin", "cherche", "cherché", "introuvable", "bonjour", "merci", "j'ai",
        }
        derja = {"mahich", "mawjouda", "lawwejt", "barcha", "fi", "mouch", "mahouche", "nheb", "tawa", "bech", "bch"}
        if tokens & french or tokens & derja:
            return "unsupported"
        english = {
            "the", "a", "an", "i", "we", "they", "my", "our", "is", "are", "was", "can't", "cannot",
            "find", "found", "need", "looking", "pharmacy", "medicine", "drug", "available", "stock",
            "shortage", "out", "back", "got", "has", "have", "no", "not", "anywhere", "please",
        }
        return "supported" if tokens & english else "uncertain"

    def analyze(self, text: str) -> AnalysisResult:
        language = self.language_status(text)
        if language != "supported":
            return {
                "label": None,
                "confidence": None,
                "model_version": self.model_version,
                "status": "unsupported_language" if language == "unsupported" else "requires_review",
                "error_code": "language_not_supported" if language == "unsupported" else "language_uncertain",
            }
        if self._model is None or self._metadata is None:
            raise RuntimeError("NLP model is not ready.")

        probabilities = self._model.predict_proba([text])[0]
        classes = [str(label) for label in self._model.classes_]
        best_index = max(range(len(classes)), key=lambda index: probabilities[index])
        confidence = float(probabilities[best_index])
        return {
            "label": classes[best_index],
            "confidence": confidence,
            "model_version": self.model_version,
            "status": "completed" if confidence >= REVIEW_THRESHOLD else "requires_review",
            "error_code": None if confidence >= REVIEW_THRESHOLD else "low_confidence",
        }
