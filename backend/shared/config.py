"""
Database configuration and settings for supermarket microservices.
"""
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

# Load .env file from project root
# Search for .env in parent directories (handles running from different locations)
_current_dir = Path(__file__).resolve().parent
for _parent in [_current_dir, *_current_dir.parents]:
    _env_file = _parent / ".env"
    if _env_file.exists():
        load_dotenv(_env_file)
        break


@dataclass
class DatabaseSettings:
    """Database configuration settings."""

    # PostgreSQL connection settings
    postgres_user: str = "supermarket_user"
    postgres_password: str = "supermarket_pass"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "supermarket_db"

    # Connection pool settings
    pool_size: int = 5
    max_overflow: int = 10
    pool_timeout: int = 30
    pool_recycle: int = 1800  # 30 minutes

    # Debug settings
    echo_sql: bool = False

    @property
    def database_url(self) -> str:
        """Construct database URL from components."""
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @classmethod
    def from_env(cls) -> "DatabaseSettings":
        """Create settings from environment variables."""
        return cls(
            postgres_user=os.getenv("POSTGRES_USER", "supermarket_user"),
            postgres_password=os.getenv("POSTGRES_PASSWORD", "supermarket_pass"),
            postgres_host=os.getenv("POSTGRES_HOST", "localhost"),
            postgres_port=int(os.getenv("POSTGRES_PORT", "5432")),
            postgres_db=os.getenv("POSTGRES_DB", "supermarket_db"),
            pool_size=int(os.getenv("DB_POOL_SIZE", "5")),
            max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "10")),
            pool_timeout=int(os.getenv("DB_POOL_TIMEOUT", "30")),
            pool_recycle=int(os.getenv("DB_POOL_RECYCLE", "1800")),
            echo_sql=os.getenv("DB_ECHO_SQL", "false").lower() == "true",
        )


@lru_cache()
def get_database_settings() -> DatabaseSettings:
    """Get cached database settings instance."""
    return DatabaseSettings.from_env()


def get_database_url() -> str:
    """
    Get database URL from environment or settings.

    Priority:
    1. DATABASE_URL environment variable (for Docker/production)
    2. Constructed from individual settings
    """
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url
    return get_database_settings().database_url

