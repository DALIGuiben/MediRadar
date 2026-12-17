"""Private, in-memory PaddleOCR worker. Never writes uploaded documents to disk."""
from contextlib import asynccontextmanager
import asyncio
import io
import json
import os
import secrets
from threading import Lock
from pathlib import Path

import fitz
import numpy as np
from fastapi import FastAPI, Header, HTTPException, Request
from PIL import Image, ImageOps, UnidentifiedImageError
MODEL_CACHE = Path(__file__).resolve().parent / "model_cache"
MODEL_CACHE.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("PADDLE_PDX_CACHE_HOME", str(MODEL_CACHE))
# Paddle's legacy dataset helper writes under expanduser('~') at import time.
# Scope that Windows-only cache lookup to this worker's local model cache.
if os.name == "nt":
    os.environ["USERPROFILE"] = str(MODEL_CACHE)
from paddleocr import PaddleOCR

MAX_BYTES = 12 * 1024 * 1024
MAX_PAGES = 5
MAX_PIXELS = 24_000_000
token = os.environ.get("OCR_WORKER_TOKEN", "")
model = None
model_error = None
model_lock = Lock()
slots = asyncio.Semaphore(1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global model, model_error
    try:
        cache = os.environ.get("PADDLE_PDX_CACHE_HOME")
        if cache:
            os.environ["PADDLE_PDX_CACHE_HOME"] = cache
        model = PaddleOCR(text_detection_model_name="PP-OCRv5_mobile_det",
                          text_recognition_model_name="latin_PP-OCRv5_mobile_rec",
                          device="cpu", engine="paddle_static",
                          engine_config={"enable_new_ir": False, "run_mode": "paddle", "cpu_threads": 2},
                          use_doc_orientation_classify=False,
                          use_doc_unwarping=False, use_textline_orientation=False)
    except Exception as exc:
        model_error = type(exc).__name__
        import logging
        logging.getLogger(__name__).exception("Local PaddleOCR model initialization failed.")
    yield


app = FastAPI(title="MediRadar local OCR", lifespan=lifespan)


def validate_image(data: bytes) -> Image.Image:
    try:
        image = Image.open(io.BytesIO(data))
        if image.format not in {"PNG", "JPEG"}:
            raise HTTPException(415, "Format non pris en charge (PNG/JPEG requis).")
        if image.width * image.height > MAX_PIXELS:
            raise HTTPException(413, "Image trop grande pour être traitée.")
        image.load()
        return ImageOps.exif_transpose(image).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(422, "Image invalide ou illisible.") from None


def parse_upload(data: bytes, max_pages: int):
    if data.startswith(b"%PDF-"):
        try:
            document = fitz.open(stream=data, filetype="pdf")
        except Exception:
            raise HTTPException(422, "PDF invalide ou illisible.") from None
        if document.page_count < 1 or document.page_count > max_pages:
            raise HTTPException(413, f"Le PDF doit contenir de 1 à {max_pages} pages.")
        images = []
        for page in document:
            pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
            if pix.width * pix.height > MAX_PIXELS:
                raise HTTPException(413, "Une page PDF dépasse la limite de traitement.")
            images.append(Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB"))
        document.close()
        return images
    return [validate_image(data)]


def ocr_one(image):
    with model_lock:
        result = model.predict(np.asarray(image))
    lines = []
    for page in result:
        raw = getattr(page, "json", {})
        raw = raw() if callable(raw) else raw
        raw = json.loads(raw) if isinstance(raw, str) else raw
        payload = raw.get("res", raw) if isinstance(raw, dict) else {}
        boxes = payload.get("rec_polys", payload.get("rec_boxes", []))
        if hasattr(boxes, "tolist"):
            boxes = boxes.tolist()
        for index, value in enumerate(payload.get("rec_texts", [])):
            text = str(value).strip()
            if text:
                lines.append({"text": text, "box": boxes[index] if index < len(boxes) else None})
    return lines


@app.get("/health")
def health():
    return {"status": "ready" if model is not None else "unavailable",
            "engine": "PaddleOCR", "version": "3.7.0", "model": "PP-OCRv5 French mobile", "device": "cpu",
            "modelError": model_error}


@app.post("/ocr")
async def recognize(request: Request, x_ocr_worker_token: str | None = Header(default=None),
                    x_ocr_max_pages: int = Header(default=MAX_PAGES, ge=1, le=MAX_PAGES)):
    if not token or not x_ocr_worker_token or not secrets.compare_digest(token, x_ocr_worker_token):
        raise HTTPException(401, "Worker authentication required.")
    if model is None:
        raise HTTPException(503, "OCR local indisponible.")
    try:
        await asyncio.wait_for(slots.acquire(), timeout=3)
    except asyncio.TimeoutError:
        raise HTTPException(429, "Un document est déjà en cours de lecture. Réessayez dans quelques instants.") from None
    try:
        body = bytearray()
        async for chunk in request.stream():
            if len(body) + len(chunk) > MAX_BYTES:
                raise HTTPException(413, "Fichier trop volumineux.")
            body.extend(chunk)
        data = bytes(body)
        try:
            images = parse_upload(data, x_ocr_max_pages)
            pages = await asyncio.wait_for(asyncio.to_thread(lambda: [ocr_one(img) for img in images]), timeout=90)
        except HTTPException:
            raise
        except asyncio.TimeoutError:
            raise HTTPException(504, "Le traitement OCR a dépassé le délai autorisé.") from None
        except Exception:
            raise HTTPException(503, "La reconnaissance locale a échoué.") from None
    finally:
        slots.release()
    return {"status": "completed", "pages_processed": len(pages),
            "raw_text": "\n".join(line["text"] for page in pages for line in page),
            "pages": pages, "requires_confirmation": True}
