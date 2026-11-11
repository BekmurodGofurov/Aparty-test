"""Order Service settings. Every value comes from the environment (or .env)."""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

SERVICE_DIR = Path(__file__).resolve().parents[1]
MIN_JWT_SECRET_LENGTH = 32


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=SERVICE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    service_name: str = "order-service"
    database_url: str
    rabbitmq_url: str
    jwt_secret_key: str = Field(min_length=MIN_JWT_SECRET_LENGTH)
    jwt_algorithm: str = "HS256"
    jwt_issuer: str = "aparty-iam"
    jwt_audience: str = "aparty-api"
    catalog_service_url: str
    catalog_request_timeout_seconds: float = 3.0
    iam_service_url: str
    iam_request_timeout_seconds: float = 3.0
    cors_origins: str
    # Booking dates are calendar days in this zone, not in the server's.
    timezone: str = "Asia/Tashkent"
    max_booking_days: int = 365
    max_pending_bookings_per_user: int = 10
    db_pool_size: int = 5
    db_max_overflow: int = 10

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
