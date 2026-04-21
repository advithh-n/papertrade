from pydantic_settings import BaseSettings
from pydantic import model_validator
from decimal import Decimal


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://papertrade:papertrade_dev@localhost:5433/papertrade"
    redis_url: str = "redis://localhost:6380/0"
    environment: str = "development"

    # JWT — use env vars in production (newlines as \n), file paths in dev
    jwt_private_key: str = ""
    jwt_public_key: str = ""
    jwt_private_key_path: str = "keys/private.pem"
    jwt_public_key_path: str = "keys/public.pem"
    jwt_access_token_expire_minutes: int = 15
    jwt_refresh_token_expire_days: int = 7
    jwt_algorithm: str = "RS256"

    finnhub_api_key: str = ""

    cors_origins: str = "http://localhost:3000"

    app_name: str = "PaperTrade"
    starting_balance: Decimal = Decimal("100000.00")
    daily_xp_cap: int = 800

    model_config = {"env_file": ".env", "extra": "ignore"}

    @model_validator(mode="after")
    def fix_database_url(self):
        # Render provides postgres:// but asyncpg needs postgresql+asyncpg://
        url = self.database_url
        if url.startswith("postgres://"):
            self.database_url = url.replace("postgres://", "postgresql+asyncpg://", 1)
        elif url.startswith("postgresql://"):
            self.database_url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]


settings = Settings()
