from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.capabilities import CAPABILITIES
from app.service import verify_text


class VerifyTextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=200_000)
    detector_id: str = "google-synthid-local"


app = FastAPI(title="AI Text Watermark Detector by Jair Lima", version="0.1.0")


@app.get("/liveness")
def liveness() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/readiness")
def readiness() -> dict[str, object]:
    return {"status": "ready", "synthid_profile_configured": False}


@app.get("/v1/detectors")
def detectors() -> dict[str, object]:
    return {"capabilities": CAPABILITIES}


@app.post("/v1/verify/text")
def verify(request: VerifyTextRequest) -> dict[str, object]:
    try:
        return verify_text(request.text, request.detector_id)
    except (ValueError, KeyError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
