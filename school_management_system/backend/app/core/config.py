from pathlib import Path
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError


# Find the backend directory
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    # Load environment variables from backend/.env
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8-sig",
        extra="ignore",
        hide_input_in_errors=True,
    )

    # Store database URL securely
    database_url: SecretStr

    school_api_key: SecretStr | None = None
    jwt_secret: SecretStr = Field(min_length=32)

    @property
    def sqlalchemy_url(self) -> URL:

        try:
            url = make_url(
                self.database_url.get_secret_value().strip()
            )
        except (ArgumentError, ValueError):
            raise ValueError(
                "Check DATABASE_URL in backend/.env"
            ) from None

        # Validate the database type
        if url.drivername not in {
            "postgres",
            "postgresql",
            "postgresql+psycopg",
        }:
            raise ValueError(
                "DATABASE_URL must be a PostgreSQL URL"
            )

        if not url.host or not url.database:
            raise ValueError(
                "DATABASE_URL needs a hostname and database name"
            )

        # Use Psycopg 3 driver
        url = url.set(drivername="postgresql+psycopg")

        # Require an encrypted database connection
        if url.query.get("sslmode") not in {
            "verify-full",
            "verify-ca",
        }:
            url = url.update_query_dict(
                {"sslmode": "require"}
            )

        return url


# Create settings object
settings = Settings()
