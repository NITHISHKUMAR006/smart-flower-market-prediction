from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    app_name: str = "Flower Market Intelligence API"
    database_url: str = "postgresql+psycopg://postgres:password@localhost:5432/flower_market"
    cors_origins: str = "http://localhost:5173"
    price_csv_path: str = "datasets/flower_prices.csv"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
