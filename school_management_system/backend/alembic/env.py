from logging.config import fileConfig

from alembic import context
from alembic.util import CommandError

from app.db.base import Base
from app.db.database import engine

# Register database models
from app.models.student import Student, Classroom

from app.models.auth import User, LoginSession


# Configure logging
if context.config.config_file_name:
    fileConfig(context.config.config_file_name)


# Load SQLAlchemy model metadata
target_metadata = Base.metadata


# Prevent autogeneration from overwriting a migration with the same ID.
revision_id = getattr(context.config.cmd_opts, "rev_id", None)
if revision_id and any(
    rev.revision == revision_id for rev in context.script.walk_revisions()
):
    raise CommandError(
        f"Revision {revision_id} already exists. Omit --rev-id or choose a new ID."
    )


# Offline migration
if context.is_offline_mode():

    context.configure(
        dialect_name="postgresql",
        target_metadata=target_metadata,
        literal_binds=True,
    )

    with context.begin_transaction():
        context.run_migrations()


# Online migration
else:

    with engine.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()
