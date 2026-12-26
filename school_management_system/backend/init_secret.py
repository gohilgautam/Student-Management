from pathlib import Path
from secrets import token_hex

from dotenv import dotenv_values, set_key


def main():

    path = Path(__file__).resolve().with_name(".env")

    path.touch(mode=0o600, exist_ok=True)

    # Preserve an existing secret
    if dotenv_values(
        path,
        encoding="utf-8-sig"
    ).get("JWT_SECRET"):

        print("Existing JWT_SECRET kept.")
        return

    # Generate a random JWT signing secret
    set_key(
        str(path),
        "JWT_SECRET",
        token_hex(32),
        quote_mode="never",
        encoding="utf-8-sig"
    )

    print("JWT secret generated successfully")


if __name__ == "__main__":
    main()