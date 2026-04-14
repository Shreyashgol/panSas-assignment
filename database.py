import os
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SQLITE_DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'app.db')}"
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_SQLITE_DATABASE_URL).strip()


def _sqlite_engine():
    return create_engine(
        DEFAULT_SQLITE_DATABASE_URL,
        connect_args={"check_same_thread": False},
    )


def _build_engine(database_url: str):
    database_url = (database_url or DEFAULT_SQLITE_DATABASE_URL).strip()

    engine_kwargs = {}
    if database_url.startswith("sqlite"):
        engine_kwargs["connect_args"] = {"check_same_thread": False}

    try:
        engine = create_engine(database_url, **engine_kwargs)
    except ModuleNotFoundError as exc:
        # Let local development and tests run even if a Postgres driver
        # is not installed in the current environment.
        if exc.name != "psycopg2":
            raise
        return _sqlite_engine()

    if database_url.startswith("sqlite"):
        return engine

    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
    except OperationalError:
        # If the configured remote database is unreachable, fall back to the
        # local SQLite database so the existing app.db data remains visible.
        return _sqlite_engine()

    return engine


engine = _build_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
