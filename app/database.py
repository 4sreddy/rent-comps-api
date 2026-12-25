import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()


def get_url():
    if "DATABASE_URL" in os.environ:
        url = make_url(os.environ["DATABASE_URL"])
        return url.set(drivername="postgresql+psycopg")

    return URL.create(
        drivername="postgresql+psycopg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=5432,
        database=os.environ["POSTGRES_DB"],
    )


engine = create_engine(get_url(), pool_pre_ping=True)
SessionLocal = sessionmaker(engine)


class Base(DeclarativeBase):
    pass


def get_session():
    with SessionLocal() as session:
        yield session