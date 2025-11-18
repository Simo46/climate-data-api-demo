from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database configuration (obbligatori, devono essere nel .env)
    db_driver: str = "postgresql"
    db_database: str = ""
    db_username: str = ""
    db_password: str = ""
    db_host: str = "127.0.0.1"
    db_port: int = 5432

    # Application configuration
    env: str = "development"
    debug: bool = False
    api_title: str = "Climate API"
    api_version: str = "1.0.0"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }

    @property
    def database_url(self) -> str:
        """Costruisce l'URL del database dalle variabili d'ambiente"""
        return f"{self.db_driver}://{self.db_username}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_database}"

# Istanza globale delle settings
settings = Settings()