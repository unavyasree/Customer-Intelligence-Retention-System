
import os

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.engine import URL, make_url

# Locate the project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables from the root .env file
load_dotenv(PROJECT_ROOT / ".env")


# Read database credentials
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


# Check required environment variables
if not all([DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD]):
    raise ValueError("Database configuration is incomplete. Check your .env file.")


# PostgreSQL connection URL
DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    parsed_url = make_url(DATABASE_URL)

    if parsed_url.drivername in ("postgres", "postgresql"):
        DATABASE_URL = parsed_url.set(
            drivername="postgresql+psycopg"
        )
    else:
        DATABASE_URL = parsed_url

else:
    if not all([DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD]):
        raise ValueError(
            "Database configuration is incomplete. Check your .env file."
        )

    DATABASE_URL = URL.create(
        drivername="postgresql+psycopg",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=int(DB_PORT),
        database=DB_NAME
    )

engine = create_engine(DATABASE_URL, pool_pre_ping=True)


# Create database engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Base class for database models
Base = declarative_base()


# Database dependency for FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
