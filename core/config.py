import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    database_url: str
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if value is None or not value.strip():
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value.strip()


@lru_cache
def get_settings() -> Settings:
    database_url = _require_env("DATABASE_URL")
    if not database_url.startswith("postgresql"):
        raise RuntimeError("DATABASE_URL must use a postgresql scheme")

    secret_key = _require_env("SECRET_KEY")
    if len(secret_key) < 14:
        raise RuntimeError("SECRET_KEY must be at least 14 characters")

    algorithm = os.getenv("ALGORITHM", "HS256").strip() or "HS256"

    expire_raw = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    try:
        access_token_expire_minutes = int(expire_raw)
    except ValueError as exc:
        raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be an integer") from exc
    if access_token_expire_minutes < 1 or access_token_expire_minutes > 60 * 24 * 7:
        raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be between 1 and 10080")

    return Settings(
        database_url=database_url,
        secret_key=secret_key,
        algorithm=algorithm,
        access_token_expire_minutes=access_token_expire_minutes,
    )
