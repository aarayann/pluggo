from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Load configuration from .env
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    database_url: str
    secret_key: str

    access_token_minutes: int = 30
    refresh_token_days: int = 1

    # Pluggo business rules
    allowed_durations_minutes: list[int] = [30, 60, 90]
    grace_minutes: int = 15

    @property
    def sqlalchemy_url(self) -> str:
        return self.database_url.replace(
            "postgresql://",
            "postgresql+psycopg://",
            1
        )


settings = Settings()
