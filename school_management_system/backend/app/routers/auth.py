from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Response
)

from fastapi.security import OAuth2PasswordRequestForm

from app.core.dependencies import (
    CurrentUser,
    Database,
    Login,
    require_admin
)

from app.schemas.auth import (
    Profile,
    RefreshBody,
    Registration,
    TokenPair
)

from app.services import auth


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


# Register teacher or student
@router.post(
    "/register",
    status_code=201,
    response_model=Profile,
    dependencies=[Depends(require_admin)]
)
def register(
    data: Registration,
    db: Database
):

    return auth.create_account(db, data)


# Login API
@router.post(
    "/login",
    response_model=TokenPair
)
def login(
    form: Annotated[
        OAuth2PasswordRequestForm,
        Depends()
    ],
    db: Database,
    response: Response
):

    response.headers["Cache-Control"] = "no-store"

    return auth.login(
        db,
        form.username,
        form.password
    )


# Current user profile
@router.get(
    "/me",
    response_model=Profile
)
def me(user: CurrentUser):

    return user


# Refresh JWT tokens
@router.post(
    "/refresh",
    response_model=TokenPair
)
def refresh(
    data: RefreshBody,
    db: Database,
    response: Response
):

    response.headers["Cache-Control"] = "no-store"

    return auth.rotate(
        db,
        data.refresh_token.get_secret_value()
    )


# Logout API
@router.post(
    "/logout",
    status_code=204
)
def logout(
    login: Login,
    db: Database
):

    _, session = login

    db.delete(session)

    db.commit()

    return Response(status_code=204)