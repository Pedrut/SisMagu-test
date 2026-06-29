from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
import structlog

from app.core.config import settings
from app.core.logging import configure_logging
from app.presentation.api import api_router

configure_logging()
logger = structlog.get_logger()

app = FastAPI(title=settings.app_name, version="0.1.0", docs_url="/docs", openapi_url="/openapi.json")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router)


@app.middleware("http")
async def request_logger(request: Request, call_next):
    response = await call_next(request)
    logger.info("request", method=request.method, path=request.url.path, status_code=response.status_code)
    return response


@app.exception_handler(IntegrityError)
async def integrity_error_handler(_: Request, exc: IntegrityError):
    logger.warning("integrity_error", error=str(exc.orig))
    return JSONResponse(status_code=409, content={"detail": "Registro duplicado ou referencia invalida"})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
