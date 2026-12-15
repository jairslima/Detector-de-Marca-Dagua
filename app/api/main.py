"""API local. Destina-se apenas a 127.0.0.1: não há autenticação."""

from __future__ import annotations

from urllib.parse import urlsplit

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app import PRODUCT_NAME, __version__
from app.audit.chain import audit
from app.capabilities import CAPABILITIES
from app.ingest.extract import MAX_FILE_BYTES, from_bytes
from app.service import verify_text

LOCAL_HOSTS = ["127.0.0.1", "localhost", "testserver"]
MAX_REQUEST_BYTES = MAX_FILE_BYTES + 64 * 1024


class VerifyTextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=200_000)
    detector_id: str = "google-synthid-local"


app = FastAPI(title=PRODUCT_NAME, version=__version__)


@app.middleware("http")
async def local_only(request: Request, call_next):
    # Uma página web aberta no navegador não pode usar esta API (nem gastar a chave do provedor).
    origin = request.headers.get("origin")
    if origin and urlsplit(origin).hostname not in LOCAL_HOSTS:
        return JSONResponse({"detail": "origem não permitida"}, status_code=403)
    if request.method == "POST":
        length = request.headers.get("content-length", "")
        if not length.isdigit():
            return JSONResponse({"detail": "Content-Length obrigatório"}, status_code=411)
        if int(length) > MAX_REQUEST_BYTES:
            return JSONResponse({"detail": "requisição grande demais"}, status_code=413)
    return await call_next(request)


app.add_middleware(TrustedHostMiddleware, allowed_hosts=LOCAL_HOSTS)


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


@app.post("/v1/verify/file")
def verify_file(file: UploadFile = File(...), external: list[str] = Form(default=[])) -> dict[str, object]:
    data = file.file.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:  # mídia aceita mais que isso fora da API: nunca analisar cortado
        raise HTTPException(status_code=413, detail="arquivo acima de 20 MB; use a linha de comando")
    try:
        return audit(from_bytes(data, file.filename or ""), tuple(external))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
