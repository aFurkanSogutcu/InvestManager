from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "InvestManager API"
    market_data_mode: str = "live"
    cors_origins: str = "http://localhost:5173"

    @property
    def origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]


settings = Settings()
