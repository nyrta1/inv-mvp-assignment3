import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from database.session import SessionLocal, engine
from models import Base
from routes import api_router
from services.seed import run_seed

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger(__name__)


def _wait_for_database(max_attempts: int = 30, delay_seconds: float = 1.0) -> None:
    for attempt in range(1, max_attempts + 1):
        try:
            with engine.connect() as conn:
                conn.execute(select(1))
            logger.info("Database connection established")
            return
        except SQLAlchemyError:
            logger.warning(
                "Database not ready (attempt %s/%s)",
                attempt,
                max_attempts,
            )
            time.sleep(delay_seconds)
    raise RuntimeError("Could not connect to the database")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    _wait_for_database()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        run_seed(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Education Management API",
    version="1.0.0",
    description=(
        "API for authentication, admission applications, and grade management.\n\n"
        "Authentication: obtain a token from `/login`, then authorize in Swagger using "
        "`Bearer <JWT>`."
    ),
    openapi_tags=[
        {"name": "auth", "description": "Registration and JWT authentication endpoints."},
        {
            "name": "applications",
            "description": "Admission application submission and moderation endpoints.",
        },
        {"name": "grades", "description": "Grade creation and student grade retrieval."},
        {"name": "health", "description": "Service liveness endpoint."},
    ],
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router)


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    if isinstance(exc, HTTPException):
        if isinstance(exc.detail, str):
            body: dict | list = {"detail": exc.detail}
        else:
            body = {"detail": exc.detail}
        return JSONResponse(status_code=exc.status_code, content=body)
    logger.exception("Unhandled server error")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()},
    )


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
