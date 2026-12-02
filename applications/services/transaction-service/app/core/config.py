
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Transaction Service"
    APP_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"

    # Shared operational database for the MVP. 
    DATABASE_URL: str = "sqlite:///./transaction_service.db"
    ACCOUNT_SERVICE_URL: str = "http://127.0.0.1:8002"

    # Azure Event Hubs configuration
    EVENT_HUB_CONNECTION_STRING: str | None = None
    EVENT_HUB_NAME: str = "banking-transactions"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
