from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from dotenv import load_dotenv

# Load .env from backend directory if present, otherwise load from cwd
BACKEND_DIR = Path(__file__).resolve().parent.parent
backend_env = BACKEND_DIR / ".env"
if backend_env.exists():
    load_dotenv(backend_env)
else:
    load_dotenv()


def _resolve_ssl_ca_in_url(db_url: str) -> str:
    """Resolve relative ssl_ca paths against backend/ so startup works from any cwd."""
    parsed = urlsplit(db_url)
    if not parsed.query:
        return db_url

    params = parse_qsl(parsed.query, keep_blank_values=True)
    updated = False
    resolved_params = []
    for key, value in params:
        if key == "ssl_ca" and value and not Path(value).is_absolute():
            candidate = (BACKEND_DIR / value).resolve()
            if candidate.exists():
                value = candidate.as_posix()
                updated = True
        resolved_params.append((key, value))

    if not updated:
        return db_url
    return urlunsplit(parsed._replace(query=urlencode(resolved_params)))


# MySQL Database connection with pymysql
# Override DATABASE_URL env var to change credentials
DATABASE_URL = _resolve_ssl_ca_in_url(
    os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:Prasanth_14@localhost:3306/alumni_db",
    )
)

engine = create_engine(
    DATABASE_URL,
    future=True,
    pool_pre_ping=True,        # test connection before using from pool
    pool_timeout=10,           # seconds to wait for a connection from pool
    pool_recycle=280,          # recycle connections before MySQL 5min timeout
    connect_args={"connect_timeout": 10},  # TCP connect timeout in seconds
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
