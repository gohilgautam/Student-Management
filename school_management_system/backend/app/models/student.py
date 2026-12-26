from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Student(Base):

    # PostgreSQL table name
    __tablename__ = "students"

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # Unique student admission number
    admission_number: Mapped[str] = mapped_column(
        String(30),
        unique=True
    )

    # Student full name
    full_name: Mapped[str] = mapped_column(
        String(120)
    )