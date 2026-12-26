from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String
)

from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


# User account model
class User(Base):

    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('admin','teacher','student')",
            name="valid_role"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    username: Mapped[str] = mapped_column(
        String(48),
        unique=True
    )

    password_hash: Mapped[str] = mapped_column(
        String(255)
    )

    role: Mapped[str] = mapped_column(
        String(12)
    )

    is_active: Mapped[bool] = mapped_column(
        default=True
    )

    # Link an account to a student
    student_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "students.id",
            ondelete="SET NULL"
        ),
        unique=True
    )

    # Assign a teacher to a classroom
    classroom_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "classrooms.id",
            ondelete="SET NULL"
        )
    )


# Login session model
class LoginSession(Base):

    __tablename__ = "login_sessions"

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            "users.id",
            ondelete="CASCADE"
        ),
        index=True
    )

    refresh_id: Mapped[UUID] = mapped_column(
        default=uuid4
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )