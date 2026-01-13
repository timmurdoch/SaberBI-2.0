"""
Application configuration using Pydantic settings.
Environment variables are loaded from .env file.
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str

    # Valhalla Routing
    VALHALLA_URL: str = "http://localhost:8002/isochrone"

    # Security - JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Security - Passwords
    PASSWORD_MIN_LENGTH: int = 12
    PASSWORD_REQUIRE_UPPERCASE: bool = True
    PASSWORD_REQUIRE_LOWERCASE: bool = True
    PASSWORD_REQUIRE_DIGIT: bool = True
    PASSWORD_REQUIRE_SPECIAL: bool = True
    BCRYPT_ROUNDS: int = 12

    # Security - Account Lockout
    MAX_LOGIN_ATTEMPTS: int = 5
    LOCKOUT_DURATION_MINUTES: int = 15

    # Redis (for rate limiting and token blacklist)
    REDIS_URL: str = "redis://localhost:6379/0"

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:8000"

    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse comma-separated origins into list."""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(',')]

    # Application
    APP_TITLE: str = "Geospatial Sports Infrastructure Platform"
    DEBUG: bool = False
    LOG_LEVEL: str = "WARNING"

    # Limits
    MAX_UPLOAD_SIZE_MB: int = 50
    MAX_DATASET_ROWS: int = 1000000
    MAX_FACILITIES_BATCH: int = 10
    MAX_QUERY_TIMEOUT_SECONDS: int = 30
    MAX_JOINS_PER_QUERY: int = 5

    # File Upload Security
    MALWARE_SCANNING_ENABLED: bool = True
    CSV_INJECTION_PREVENTION: str = "strip"  # strip, prefix, or reject

    # Geospatial Validation
    BBOX_VALIDATION_MODE: str = "australia"  # australia, world, or custom
    AUSTRALIA_BBOX_MIN_LON: float = 110.0
    AUSTRALIA_BBOX_MAX_LON: float = 155.0
    AUSTRALIA_BBOX_MIN_LAT: float = -45.0
    AUSTRALIA_BBOX_MAX_LAT: float = -10.0

    # Monitoring
    PROMETHEUS_ENABLED: bool = True
    PROMETHEUS_PORT: int = 9090

    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
