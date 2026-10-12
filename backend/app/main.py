from fastapi import FastAPI

app = FastAPI(title="MediRadar API")


@app.get("/health")
def health():
    return {"status": "ok"}