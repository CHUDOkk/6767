import json
import hashlib
import logging
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, Field, ConfigDict

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = Path(os.getenv("MODEL_PATH", str(ROOT / "model" / "model.json")))
EVENTS_PATH = Path(os.getenv("EVENTS_PATH", str(ROOT / "data" / "events.jsonl")))
logger = logging.getLogger(__name__)
raw = MODEL_PATH.read_bytes()
model = json.loads(raw)
MODEL_VERSION = os.getenv("MODEL_VERSION", model["version"])
MODEL_SHA256 = hashlib.sha256(raw).hexdigest()

app = FastAPI(title="DevOps ML API", version="1.0.0")

class PredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    x1: Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
    x2: Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]

def calculate_score(x1: float, x2: float) -> float:
    z = model["bias"] + model["weights"][0] * x1 + model["weights"][1] * x2
    return round(1 / (1 + math.exp(-z)), 6)

@app.get("/")
def index():
    return {"service": "devops-ml-api", "docs": "/docs"}

@app.get("/healthz")
def health():
    return {"status": "ok", "model_version": MODEL_VERSION, "model_sha256": MODEL_SHA256}

@app.post("/predict")
def predict(payload: PredictRequest):
    score = calculate_score(payload.x1, payload.x2)
    result = {"score": score, "prediction": int(score >= 0.5), "model_version": MODEL_VERSION}
    event = {"timestamp": datetime.now(timezone.utc).isoformat(), **result}
    try:
        EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)
        with EVENTS_PATH.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event) + "\n")
    except OSError:
        logger.exception("Could not write prediction event")
    return result
