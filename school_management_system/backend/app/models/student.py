from datetime import date

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


# Classroom model
class Classroom(Base):

    __tablename__ = "classrooms"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(30),
        unique=True
    )

    # One classroom can contain multiple students
    students: Mapped[list["Student"]] = relationship(
        back_populates="classroom"
    )


# Student model
class Student(Base):

    __tablename__ = "students"

    # Automatically generated primary key
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # Unique admission number
    admission_number: Mapped[str] = mapped_column(
        String(30),
        unique=True
    )

    # Student name
    full_name: Mapped[str] = mapped_column(
        String(120)
    )

    # Optional date of birth
    date_of_birth: Mapped[date | None]

    # Foreign key
    classroom_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "classrooms.id",
            ondelete="SET NULL"
        ),
        index=True
    )

    # Relationship with Classroom model
    classroom: Mapped[Classroom | None] = relationship(
        back_populates="students",
        lazy="joined"
    )

    # Return classroom name
    @property
    def class_name(self) -> str | None:

        return (
            self.classroom.name
            if self.classroom
            else None
        )