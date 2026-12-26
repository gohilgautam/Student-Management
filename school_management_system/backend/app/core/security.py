from datetime import datetime, timedelta, timezone
from typing import Literal
from uuid import UUID, uuid4

import jwt

from fastapi import HTTPException
from pwdlib import PasswordHash

from app.core.config import settings
from app.models.auth import LoginSession
from app.schemas.auth import TokenPair


# Password hashing configuration
passwords = PasswordHash.recommended()


# Token expiration settings
ACCESS_TTL = timedelta(minutes=15)

SESSION_TTL = timedelta(days=7)


# JWT configuration
ISSUER = "school-api"

AUDIENCE = "school-client"

ALGORITHM = "HS256"


def now():

    return datetime.now(timezone.utc)


# Authentication exception
def unauthorized():

    return HTTPException(
        status_code=401,
        detail="Invalid credentials or expired session",
        headers={
            "WWW-Authenticate": "Bearer"
        }
    )


# Generate access and refresh tokens
def issue_pair(
    session: LoginSession
) -> TokenPair:

    issued = now()

    access_expiry = min(
        issued + ACCESS_TTL,
        session.expires_at
    )

    common = {
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": issued,
        "sub": str(session.user_id),
        "sid": str(session.id)
    }

    key = settings.jwt_secret.get_secret_value()

    # Generate access token
    access = jwt.encode(
        {
            **common,
            "kind": "access",
            "exp": access_expiry,
            "jti": str(uuid4())
        },
        key,
        algorithm=ALGORITHM
    )

    # Generate refresh token
    refresh = jwt.encode(
        {
            **common,
            "kind": "refresh",
            "exp": session.expires_at,
            "jti": str(session.refresh_id)
        },
        key,
        algorithm=ALGORITHM
    )

    return TokenPair(
        access_token=access,
        refresh_token=refresh,
        expires_in=int(
            (access_expiry - issued).total_seconds()
        )
    )


# Validate JWT token
def decode(
    token: str,
    expected: Literal["access", "refresh"]
):

    try:

        payload = jwt.decode(
            token,
            settings.jwt_secret.get_secret_value(),
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={
                "require": [
                    "sub",
                    "sid",
                    "jti",
                    "exp",
                    "iat",
                    "kind"
                ]
            }
        )

        if payload["kind"] != expected:
            raise unauthorized()

        return (
            UUID(payload["sid"]),
            payload["sub"],
            UUID(payload["jti"])
        )

    except (
        jwt.InvalidTokenError,
        TypeError,
        ValueError,
        AttributeError
    ):

        raise unauthorized() from None  