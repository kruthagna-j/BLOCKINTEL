from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator


class Settings(BaseSettings):
    app_name: str = "BLOCKINTEL VASP Finder API"
    environment: str = "development"
    database_url: str = "sqlite:///./blockintel.db"
    secret_key: str = "CHANGE_THIS_SECRET_BEFORE_DEPLOYMENT"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def validate_production_settings(self):
        if self.environment.lower() == "production":
            if len(self.secret_key) < 32 or self.secret_key == "CHANGE_THIS_SECRET_BEFORE_DEPLOYMENT":
                raise ValueError("Production SECRET_KEY must be a random value of at least 32 characters.")
            if not self.database_url.startswith(("postgresql://", "postgresql+psycopg://")):
                raise ValueError("Production DATABASE_URL must point to PostgreSQL.")
        return self


settings = Settings()
