from pydantic_settings import BaseSettings
class Settings(BaseSettings):
    app_name: str = "BLOCKINTEL VASP Finder API"
    database_url: str = "sqlite:///./blockintel.db"
    secret_key: str = "CHANGE_THIS_SECRET_BEFORE_DEPLOYMENT"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    class Config: env_file = ".env"
settings = Settings()
