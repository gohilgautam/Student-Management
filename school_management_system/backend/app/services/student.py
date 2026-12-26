from fastapi import HTTPException

from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.student import Classroom, Student
from app.schemas.student import StudentWrite


# Get individual student
def get_student(
    db: Session,
    student_id: int
) -> Student:

    student = db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


# Search, filter and paginate students
def find_students(
    db: Session,
    page: int,
    page_size: int,
    q: str,
    class_name: str | None,
    scope: int | None
):

    filters = []

    # Restrict teachers to their own classroom
    if scope is not None:
        filters.append(Student.classroom_id == scope)

    # Search by name or admission number
    if term := q.strip():

        filters.append(
            or_(
                Student.full_name.icontains(
                    term,
                    autoescape=True
                ),
                Student.admission_number.icontains(
                    term,
                    autoescape=True
                )
            )
        )

    # Filter by classroom
    if class_name is not None:

        filters.append(
            Student.classroom.has(
                name=class_name.strip()
            )
        )

    # Count matching students
    count_query = (
        select(func.count())
        .select_from(Student)
        .where(*filters)
    )

    total = db.scalar(count_query)

    # Retrieve paginated records
    query = (
        select(Student)
        .where(*filters)
        .order_by(Student.id)
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    students = db.scalars(query).all()

    return {
        "items": students,
        "total": total,
        "page": page,
        "page_size": page_size
    }


# Find or create classroom
def resolve_classroom(
    db: Session,
    name: str | None
) -> Classroom | None:

    if name is None:
        return None

    statement = (
        insert(Classroom)
        .values(name=name)
        .on_conflict_do_nothing(
            index_elements=[Classroom.name]
        )
    )

    db.execute(statement)

    return db.scalars(
        select(Classroom)
        .where(Classroom.name == name)
    ).one()


# Create or update student
def save_student(
    db: Session,
    data: StudentWrite,
    student_id: int | None = None
):

    if student_id is None:
        student = Student()
    else:
        student = get_student(db, student_id)

    try:

        classroom = resolve_classroom(
            db,
            data.class_name
        )

        student.admission_number = data.admission_number
        student.full_name = data.full_name
        student.date_of_birth = data.date_of_birth
        student.classroom = classroom

        db.add(student)

        db.commit()

    except IntegrityError as exc:

        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":

            raise HTTPException(
                status_code=409,
                detail="Admission number already exists"
            ) from None

        raise

    return student


# Delete student
def delete_student(
    db: Session,
    student_id: int
) -> None:

    student = get_student(db, student_id)

    db.delete(student)

    db.commit()
