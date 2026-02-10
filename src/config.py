from dataclasses import dataclass
from functools import lru_cache
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Mode = Literal["LOCAL", "DEV", "PROD"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class BaseConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )


class AppConfig(BaseConfig):
    app_mode: Mode = "LOCAL"
    app_log_level: LogLevel = "INFO"

    @property
    def is_prod(self) -> bool:
        return self.app_mode == "PROD"

    @property
    def is_dev(self) -> bool:
        return self.app_mode == "DEV"

    @property
    def is_local(self) -> bool:
        return self.app_mode == "LOCAL"


class BotConfig(BaseConfig):
    bot_token: str


class PGConfig(BaseConfig):
    pg_host: str
    pg_port: int
    pg_user: str
    pg_password: str
    pg_name: str

    @property
    def dsn(self) -> str:
        user = f"{self.pg_user}:{self.pg_password}"
        db = f"{self.pg_host}:{self.pg_port}/{self.pg_name}"
        return f"postgresql+asyncpg://{user}@{db}"


@dataclass
class Config:
    app: AppConfig
    bot: BotConfig
    pg: PGConfig


@lru_cache(1)
def get_config() -> Config:
    return Config(
        app=AppConfig(),
        bot=BotConfig(),
        pg=PGConfig(),
    )
