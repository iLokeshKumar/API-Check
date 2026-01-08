from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str
    GITHUB_TOKEN: str | None = None
    APP_ENV: str = "local"
    DEBUG: bool = True

    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True)

settings = Settings()
