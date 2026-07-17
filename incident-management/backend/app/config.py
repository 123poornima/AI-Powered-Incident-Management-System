from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "AI-Powered Incident Management System"
    database_url: str = "sqlite:///./incidents.db"
    # AI provider: "mock" (rule-based, offline) or a future real provider.
    ai_provider: str = "mock"

    class Config:
        env_file = ".env"


settings = Settings()
