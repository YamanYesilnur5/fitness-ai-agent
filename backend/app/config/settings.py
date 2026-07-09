from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration management.

    Loads parameters from environment variables and an optional '.env' file
    located in the application execution path.
    """

    # Foundational configuration parameters
    app_name: str = "Fitness AI Agent"
    app_version: str = "0.1.0"
    app_description: str = "Backend API for the Fitness AI Agent platform."
    environment: str = "development"
    log_level: str = "INFO"
    api_prefix: str = "/api"
    allowed_origins: list[str] = Field(default_factory=lambda: ["*"])
    database_url: str = "sqlite:///./fitness_ai_agent.db"

    # OpenAPI Configuration Metadata
    openapi_tags: list[dict[str, str]] = Field(
        default_factory=lambda: [
            {"name": "Health", "description": "System health and status endpoints."},
            {"name": "Version", "description": "Application version and metadata endpoints."},
        ]
    )

    # Settings model configuration for env load matching
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
