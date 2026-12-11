from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "BLOCKINTEL VASP Finder API"
    environment: str = "development"
    database_url: str = "sqlite:///./blockintel.db"
    secret_key: str = "CHANGE_THIS_SECRET_BEFORE_DEPLOYMENT"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore", case_sensitive=False)

    @model_validator(mode="after")
    def validate_production_settings(self):
        if self.environment.lower() == "production":
            if self.secret_key == "CHANGE_THIS_SECRET_BEFORE_DEPLOYMENT" or len(self.secret_key) < 32:
                raise ValueError("Set SECRET_KEY to a unique random value of at least 32 characters in production.")
            if not self.database_url.startswith(("postgresql://", "postgres://", "postgresql+psycopg://")):
                raise ValueError("Production requires a persistent PostgreSQL DATABASE_URL.")
        return self


settings = Settings()
