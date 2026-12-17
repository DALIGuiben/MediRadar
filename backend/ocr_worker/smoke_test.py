"""One-page in-memory smoke test for the local worker (no database or real patient data)."""
import io
import os

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont

import main


def main_test():
    token = os.environ.get("OCR_WORKER_TOKEN", "")
    if not token:
        raise SystemExit("Set OCR_WORKER_TOKEN before running this smoke test.")

    image = Image.new("RGB", (1100, 280), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=48)
    draw.text((40, 45), "Ordonnance", font=font, fill="black")
    draw.text((40, 130), "Metformine 850 mg", font=font, fill="black")
    stream = io.BytesIO()
    image.save(stream, format="PNG")

    with TestClient(main.app) as client:
        readiness = client.get("/health").json()
        if readiness.get("status") != "ready":
            raise RuntimeError(f"OCR worker failed readiness: {readiness.get('status')} ({readiness.get('modelError')})")
        response = client.post("/ocr", content=stream.getvalue(), headers={
            "Content-Type": "image/png",
            "X-OCR-Worker-Token": token,
            "X-OCR-Max-Pages": "5",
        })
        response.raise_for_status()
        result = response.json()
        if result["pages_processed"] != 1 or "metformine" not in result["raw_text"].casefold():
            raise AssertionError("Synthetic medicine text was not recognized.")
        print("OCR smoke test passed:", result["raw_text"].replace("\n", " | "))
        print("Worker:", readiness["engine"], readiness["version"], readiness["model"], readiness["device"])


if __name__ == "__main__":
    main_test()
