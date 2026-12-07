from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_FILE_PATH = ROOT_DIR / ".env"

class Settings(BaseSettings):

    database_url: str
    test_database_url: str
    sync_database_url: str
    redis_url: str

    model_config = SettingsConfigDict(env_file=ENV_FILE_PATH, extra='ignore', env_file_encoding="utf-8")


settings = Settings()