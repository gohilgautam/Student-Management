from typing import Annotated

from fastapi import Depends, HTTPException

from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session

from app.db.database import get_db

from app.models.auth import LoginSession, User

from app.services.auth import resolve_login


# OAuth2 configuration
oauth2 = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login"
)


# Database dependency
Database = Annotated[
    Session,
    Depends(get_db)
]


# Get authenticated login session
def current_login(
    db: Database,
    token: Annotated[str, Depends(oauth2)]
):

    return resolve_login(db, token)


Login = Annotated[
    tuple[User, LoginSession],
    Depends(current_login)
]


# Get current user
def current_user(login: Login):

    return login[0]


CurrentUser = Annotated[
    User,
    Depends(current_user)
]


# Admin permission
def require_admin(user: CurrentUser):

    if user.role != "admin":

        raise HTTPException(
            status_code=403,
            detail="Administrator access required"
        )

    return user