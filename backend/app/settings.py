from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    app_name: str = "AI ToDo App"
    debug: bool = True
    app_env: str = "dev"
    app_port: int = 8000
    jwt_secret: str = "change_me"
    jwt_expire_min: int = 30
    cors_origins: List[str] = ["http://localhost:5173"]
    timezone: str = "UTC"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-1.5-flash"
    rate_limit_per_min: int = 20

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
