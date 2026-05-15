from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CANARY_FABRIC_", env_file=".env", extra="ignore")

    host: str = "0.0.0.0"
    port: int = 8080
    log_level: str = "INFO"
    platform_id: str = "telco-cloud-prod-01"
    siem_webhook_url: str | None = None
    siem_webhook_token: str | None = None


settings = Settings()
