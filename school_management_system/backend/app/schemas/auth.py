from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    StringConstraints,
    model_validator
)


# Username validation
Username = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=3,
        max_length=48,
        pattern=r"^[A-Za-z0-9_.-]+$"
    )
]


# Account credentials
class Credentials(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    username: Username

    password: SecretStr = Field(
        min_length=12,
        max_length=128
    )


# Registration request
class Registration(Credentials):

    role: Literal["teacher", "student"]

    student_id: int | None = Field(
        None,
        ge=1,
        le=2147483647
    )

    class_name: str | None = Field(
        None,
        max_length=30,
        pattern=r"^[^\x00]+$"
    )

    @model_validator(mode="after")
    def check_link(self):

        if self.role == "teacher":

            if (
                not (self.class_name or "").strip()
                or self.student_id is not None
            ):
                raise ValueError(
                    "A teacher needs only class_name"
                )

        if self.role == "student":

            if (
                self.student_id is None
                or self.class_name is not None
            ):
                raise ValueError(
                    "A student needs only student_id"
                )

        return self


# User profile response
class Profile(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    username: str
    role: str
    student_id: int | None
    classroom_id: int | None


# Refresh token request
class RefreshBody(BaseModel):

    refresh_token: SecretStr = Field(
        min_length=1,
        max_length=4096
    )


# Login response
class TokenPair(BaseModel):

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int