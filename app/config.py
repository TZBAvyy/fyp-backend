from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Values are read from environment variables, then from the .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "app"
    mysql_password: str = "change_me"
    mysql_database: str = "app"


settings = Settings()
