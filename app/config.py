from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Product Management"
    database_url: str = "sqlite:///./product.db"
    debug: bool = True

    model_config = {"env_file": ".env"}


settings = Settings()
