from secrets import compare_digest

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

from app.core.config import settings


api_key = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def require_api_key(
    value: str | None = Security(api_key)
) -> None:

    secret = settings.school_api_key

    expected = (
        secret.get_secret_value()
        if secret
        else ""
    )

    if len(expected) < 32:

        raise HTTPException(
            status_code=503,
            detail="Configure SCHOOL_API_KEY"
        )

    if not value or not compare_digest(
        value.encode(),
        expected.encode()
    ):

        raise HTTPException(
            status_code=401,
            detail="Missing or invalid API key"
        )