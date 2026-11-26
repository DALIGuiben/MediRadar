from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.config import settings

url = make_url(settings.database_url).set(drivername="postgresql+asyncpg")
ssl_mode = url.query.get("sslmode")
url = url.difference_update_query(["sslmode"])
connect_args = {"timeout": 15, "command_timeout": 30}
if ssl_mode:
    connect_args["ssl"] = ssl_mode
elif url.host and url.host.endswith("supabase.com"):
    connect_args["ssl"] = "require"
engine = create_async_engine(url, pool_pre_ping=True, connect_args=connect_args)
SessionFactory = async_sessionmaker(engine, expire_on_commit=False)


async def get_session():
    async with SessionFactory() as session:
        yield session
