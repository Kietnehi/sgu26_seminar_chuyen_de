from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Local SQLite storage path for connection configs
    DATA_DIR: str = "~/.agentsql"

    # Supabase Storage — only needed for file imports (CSV/Parquet/JSON uploads)
    SUPABASE_URL: str = ""
    SUPABASE_SERVICE_ROLE_KEY: str = ""
    SUPABASE_BUCKET: str = "databridge"

    # Supabase Postgres — kept for storage_registry table (file import tracking)
    SUPABASE_DB_HOST: str = "localhost"
    SUPABASE_DB_PORT: int = 5432
    SUPABASE_DB_NAME: str = "postgres"
    SUPABASE_DB_USER: str = "postgres"
    SUPABASE_DB_PASSWORD: str = ""

    NL2SQL_SERVICE_URL: str = "http://localhost:8002"

    SERVICE_PORT: int = 8000
    SERVICE_HOST: str = "0.0.0.0"
    DEBUG: bool = False

    @property
    def database_url(self) -> str:
        return (
            f"host={self.SUPABASE_DB_HOST} "
            f"port={self.SUPABASE_DB_PORT} "
            f"dbname={self.SUPABASE_DB_NAME} "
            f"user={self.SUPABASE_DB_USER} "
            f"password={self.SUPABASE_DB_PASSWORD}"
        )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
