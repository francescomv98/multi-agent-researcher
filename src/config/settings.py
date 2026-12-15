from functools import lru_cache
from pydantic import Field, SecretStr, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from src.paths import ENV_FILE


class ConfigError(RuntimeError):
    """Raised when the settings in .env are missing or invalid."""


class Settings(BaseSettings):

    openai_api_key: SecretStr
    serper_api_key: SecretStr
    model_name: str = "gpt-4.1-mini"
    temperature: float = Field(default=0.2, ge=0, le=2)
    llm_timeout: float = Field(default=120, gt=0)
    llm_max_retries: int = Field(default=2, ge=0)
    verbose: bool = True

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        extra="ignore"
    )

    @field_validator("openai_api_key", "serper_api_key")
    @classmethod
    def not_blank(cls, value: SecretStr) -> SecretStr:
        if not value.get_secret_value().strip():
            raise ValueError("must not be empty")
        return value


@lru_cache
def get_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as e:
        problems = "; ".join(
            f"{'.'.join(str(p) for p in err['loc']).upper()}: {err['msg']}"
            for err in e.errors()
        )
        raise ConfigError(f"Invalid configuration in {ENV_FILE} ({problems})") from None
