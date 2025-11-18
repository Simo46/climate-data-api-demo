from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Application configuration
    app_port: int = 8001
    env: str = "development"
    debug: bool = False
    api_title: str = "Climate ML Service"
    api_version: str = "1.0.0"

    # ML configuration
    model_path: str = "app/models"
    temperature_model_name: str = "temperature_model.joblib"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }

# Istanza globale delle settings
settings = Settings()
