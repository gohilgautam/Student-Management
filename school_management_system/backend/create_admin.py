from getpass import getpass

from fastapi import HTTPException
from pydantic import ValidationError

from app.db.database import SessionLocal
from app.schemas.auth import Credentials
from app.services.auth import create_account


def main():

    name = input("Admin username: ").strip()

    password = getpass("New password: ")

    confirm_password = getpass(
        "Confirm password: "
    )

    if password != confirm_password:

        raise SystemExit(
            "Passwords do not match"
        )

    try:

        data = Credentials(
            username=name,
            password=password
        )

    except ValidationError as error:
        fields = {item["loc"][0] for item in error.errors(include_input=False)}
        if "username" in fields:
            raise SystemExit(
                "Username must be 3-48 characters using letters A-Z, "
                "digits, underscores, periods or hyphens."
            ) from None
        raise SystemExit("Password must be 12-128 characters.") from None

    try:
        with SessionLocal() as db:

            admin = create_account(
                db,
                data,
                local_admin=True
            )

            print(
                f"Created admin {admin.username}"
            )

    except HTTPException as error:

        raise SystemExit(error.detail) from None


if __name__ == "__main__":
    main()
