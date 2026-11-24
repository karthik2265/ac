from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    execution_timeout_seconds: int = 10
    runner_image: str = "ac-runner:latest"
    k8s_namespace: str = "default"
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/ac"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
