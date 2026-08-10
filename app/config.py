from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Product Management"
    database_url: str = "sqlite:///./product.db"
    debug: bool = True
    allowed_networks: str = "127.0.0.0/8,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16,100.64.0.0/10"

    model_config = {"env_file": ".env"}


settings = Settings()
