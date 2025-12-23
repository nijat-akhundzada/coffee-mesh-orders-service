from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    kitchen_service_url: str = "http://localhost:3000/kitchen"
    payments_service_url: str = "http://localhost:3001/payments"


settings = Settings()
