from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Anthropic
    ANTHROPIC_API_KEY: str = ""

    # Business Central
    BC_TENANT_ID: str = ""
    BC_CLIENT_ID: str = ""
    BC_CLIENT_SECRET: str = ""
    BC_ENVIRONMENT: str = "sandbox"
    BC_COMPANY_ID: str = ""

    # App
    APP_ENV: str = "development"
    SECRET_KEY: str = "dev-secret-key"

    @property
    def bc_configured(self) -> bool:
        return all([self.BC_TENANT_ID, self.BC_CLIENT_ID,
                    self.BC_CLIENT_SECRET, self.BC_COMPANY_ID])

    @property
    def anthropic_configured(self) -> bool:
        return bool(self.ANTHROPIC_API_KEY)

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
