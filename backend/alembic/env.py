import asyncio
from alembic import context
from app.db.base import Base, SCHEMA
from app.db.session import engine
from app.models import doctor  # noqa: F401
from app.models import platform  # noqa: F401
from app.models import knowledge  # noqa: F401


def include_name(name, type_, parent_names):
    if type_ == "schema":
        return name == SCHEMA
    return True


def migrate(connection):
    context.configure(connection=connection, target_metadata=Base.metadata,
        include_schemas=True, include_name=include_name,
        version_table="mediradar_alembic_version", compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


async def online():
    async with engine.connect() as connection:
        await connection.run_sync(migrate)
    await engine.dispose()


if context.is_offline_mode():
    context.configure(url="postgresql+asyncpg://", target_metadata=Base.metadata,
        literal_binds=True, include_schemas=True, version_table="mediradar_alembic_version")
    with context.begin_transaction():
        context.run_migrations()
else:
    asyncio.run(online())
