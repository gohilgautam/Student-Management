from datetime import date
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)


ClassName = Annotated[
    str,
    Field(min_length=1, max_length=30)
]


# Create and update request schema
class StudentWrite(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    admission_number: str = Field(
        min_length=1,
        max_length=30
    )

    full_name: str = Field(
        min_length=1,
        max_length=120
    )

    date_of_birth: date | None = None

    class_name: ClassName | None = None

    # Validate date of birth
    @field_validator("date_of_birth")
    @classmethod
    def validate_birth_date(cls, value):

        if value is not None and value > date.today():
            raise ValueError(
                "Birth date cannot be in the future"
            )

        return value

    # Reject invalid database characters
    @field_validator(
        "full_name",
        "admission_number",
        "class_name"
    )
    @classmethod
    def reject_null_bytes(cls, value):

        if value is not None and "\x00" in value:
            raise ValueError(
                "Null characters are not allowed"
            )

        return value


# Response schema
class StudentRead(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    admission_number: str
    full_name: str
    date_of_birth: date | None
    class_name: str | None


# Pagination response schema
class StudentPage(BaseModel):

    items: list[StudentRead]
    total: int
    page: int
    page_size: int