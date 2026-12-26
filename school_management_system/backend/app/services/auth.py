from uuid import uuid4

from fastapi import HTTPException

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    SESSION_TTL,
    decode,
    issue_pair,
    now,
    passwords,
    unauthorized
)

from app.models.auth import LoginSession, User

from app.models.student import Classroom, Student

from app.schemas.auth import Credentials, Registration


DUMMY_HASH = passwords.hash(uuid4().hex)


# Create new user account
def create_account(
    db: Session,
    data: Credentials,
    *,
    local_admin: bool = False
):

    user = User(
        username=data.username.lower(),
        role="admin"
    )

    if not local_admin:

        if not isinstance(data, Registration):

            raise HTTPException(
                422,
                "Choose a teacher or student account"
            )

        user.role = data.role

        if data.role == "student":

            if db.get(Student, data.student_id) is None:

                raise HTTPException(
                    404,
                    "Student not found"
                )

            user.student_id = data.student_id

        else:

            user.classroom_id = db.scalar(
                select(Classroom.id).where(
                    Classroom.name == data.class_name.strip()
                )
            )

            if user.classroom_id is None:

                raise HTTPException(
                    404,
                    "Classroom not found"
                )

    # Hash user password
    user.password_hash = passwords.hash(
        data.password.get_secret_value()
    )

    db.add(user)

    try:

        db.commit()

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            409,
            "Username or student link already in use, or linked record changed"
        ) from None

    return user


# Check active account
def enabled(user: User | None) -> bool:

    if user is None or not user.is_active:
        return False

    return (
        user.role == "admin"

        or (
            user.role == "student"
            and user.student_id is not None
        )

        or (
            user.role == "teacher"
            and user.classroom_id is not None
        )
    )


# Login user
def login(
    db: Session,
    username: str,
    password: str
):

    if (
        len(password) > 128
        or len(username) > 48
        or "\x00" in username
    ):
        raise unauthorized()

    user = db.scalar(
        select(User).where(
            User.username == username.strip().lower()
        )
    )

    valid = passwords.verify(
        password,
        user.password_hash if user else DUMMY_HASH
    )

    if not valid or not enabled(user):
        raise unauthorized()

    # Create login session
    session = LoginSession(
        user_id=user.id,
        expires_at=now() + SESSION_TTL
    )

    db.add(session)

    db.flush()

    result = issue_pair(session)

    db.commit()

    return result


# Validate user and login session
def resolve_login(
    db: Session,
    token: str,
    *,
    refresh: bool = False
):

    sid, subject, jti = decode(
        token,
        "refresh" if refresh else "access"
    )

    query = select(LoginSession).where(
        LoginSession.id == sid
    )

    if refresh:

        query = query.with_for_update()

    session = db.scalar(query)

    if (
        session is None
        or str(session.user_id) != subject
        or session.expires_at <= now()
    ):
        raise unauthorized()

    if refresh and session.refresh_id != jti:
        raise unauthorized()

    user = db.get(User, session.user_id)

    if not enabled(user):
        raise unauthorized()

    return user, session


# Rotate refresh token
def rotate(
    db: Session,
    token: str
):

    _, session = resolve_login(
        db,
        token,
        refresh=True
    )

    session.refresh_id = uuid4()

    result = issue_pair(session)

    db.commit()

    return result