from alembic import context

from app.db import models  # noqa: F401  (import so Alembic can see the tables)
from app.db.database import engine
from app.db.models import Base

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)

    with context.begin_transaction():
        context.run_migrations()
