"""Session 6 FastAPI contract, serving the trusted model baked into this image."""
import hashlib
import io
import json
import logging
import os
from pathlib import Path
from typing import Annotated

import joblib
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StringConstraints

app = FastAPI(title="SMS Classifier")
bundle = Path(__file__).with_name("bundle")
receipt = json.loads((bundle / "manifest.json").read_text())
model_bytes = (bundle / "model.joblib").read_bytes()
if hashlib.sha256(model_bytes).hexdigest() != receipt["model_sha256"]:
    raise ValueError("Bundled model failed its release checksum")
pipeline = joblib.load(io.BytesIO(model_bytes))
logger = logging.getLogger("uvicorn.error")


class SMSRequest(BaseModel):
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2048)]


@app.exception_handler(RequestValidationError)
async def invalid_payload(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": "Expected a nonempty message (max 2048 characters)."})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/version")
def release():
    return {key: receipt[key] for key in ("model_version", "dataset_sha256", "model_sha256")} | {
        "source_revision": os.environ.get("SOURCE_REVISION", "local-worktree")}


@app.post("/predict")
def predict(payload: SMSRequest):
    label = str(pipeline.predict([payload.message])[0])
    logger.info("prediction_served model_version=%s", receipt["model_version"])
    return {"label": label}
