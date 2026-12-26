from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Path,
    Query,
    Response
)

from sqlalchemy.orm import Session

from app.core.security import require_api_key
from app.db.database import get_db

from app.schemas.student import (
    StudentWrite,
    StudentRead,
    StudentPage
)

from app.services import student as service


# Create student router
router = APIRouter(
    prefix="/api/v1/students",
    tags=["Students"],
    dependencies=[Depends(require_api_key)]
)


# Database dependency
Database = Annotated[
    Session,
    Depends(get_db)
]


# Validate student ID
StudentID = Annotated[
    int,
    Path(ge=1, le=2147483647)
]


# 1. Create Student
@router.post(
    "/",
    response_model=StudentRead,
    status_code=201
)
def create_student(
    data: StudentWrite,
    db: Database
):

    return service.save_student(db, data)


# 2. Get All Students
@router.get(
    "/",
    response_model=StudentPage
)
def list_students(
    db: Database,

    page: int = Query(
        1,
        ge=1,
        le=2147483647
    ),

    page_size: int = Query(
        10,
        ge=1,
        le=100
    ),

    q: str = Query(
        "",
        max_length=120,
        pattern=r"^[^\x00]*$"
    ),

    class_name: str | None = Query(
        None,
        min_length=1,
        max_length=30,
        pattern=r"^[^\x00]*$"
    )
):

    return service.find_students(
        db,
        page,
        page_size,
        q,
        class_name
    )


# 3. Get Individual Student
@router.get(
    "/{student_id}",
    response_model=StudentRead
)
def read_student(
    student_id: StudentID,
    db: Database
):

    return service.get_student(
        db,
        student_id
    )


# 4. Update Student
@router.put(
    "/{student_id}",
    response_model=StudentRead
)
def replace_student(
    student_id: StudentID,
    data: StudentWrite,
    db: Database
):

    return service.save_student(
        db,
        data,
        student_id
    )


# 5. Delete Student
@router.delete(
    "/{student_id}",
    status_code=204
)
def remove_student(
    student_id: StudentID,
    db: Database
):

    service.delete_student(
        db,
        student_id
    )

    return Response(status_code=204)