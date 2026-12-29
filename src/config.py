
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load environment variables
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(ENV_FILE)


# Database configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "retail_warehouse")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")


# Validate password
if not DB_PASSWORD:
    raise RuntimeError(
        "DB_PASSWORD is missing. Check your .env file."
    )


# Create SQLAlchemy database URL
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)
