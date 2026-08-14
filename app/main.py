import hashlib
from typing import Annotated

from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel, StringConstraints
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.config import get_settings

settings = get_settings()


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        response.headers["Cache-Control"] = "no-store"
        return response


TextInput = Annotated[str, StringConstraints(min_length=1, max_length=1024)]


class HashRequest(BaseModel):
    text: TextInput


class HashResponse(BaseModel):
    algorithm: str
    digest: str


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    docs_url="/docs" if settings.enable_docs else None,
    redoc_url=None,
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.allowed_hosts_list,
)
app.add_middleware(SecurityHeadersMiddleware)


@app.get("/", tags=["meta"])
def root() -> dict[str, str]:
    return {
        "service": settings.app_name,
        "status": "ok",
        "environment": settings.environment,
    }


@app.get("/healthz", tags=["meta"])
def healthcheck() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/v1/hash", response_model=HashResponse, tags=["demo"])
def sha256_hash(payload: HashRequest) -> HashResponse:
    digest = hashlib.sha256(payload.text.encode("utf-8")).hexdigest()
    return HashResponse(algorithm="sha256", digest=digest)
