from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    execution_timeout_seconds: int = 10
    runner_image: str = "ac-runner:latest"
    k8s_namespace: str = "default"
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/ac"
    github_client_id: str = ""
    github_client_secret: str = ""
    jwt_secret: str = "dev-secret-change-in-production!!"
    admin_api_key: str = "dev-admin-key"
    allowed_origins: str = "http://localhost:5173"

    model_config = {"env_file": ".env", "extra": "ignore"}

    @property
    def asyncpg_database_url(self) -> str:
        # Neon (and other providers) give a plain postgresql:// URL;
        # SQLAlchemy needs postgresql+asyncpg:// to pick the right driver.
        # Also replace sslmode= with ssl= which is what asyncpg understands.
        url = self.database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
        url = url.replace("sslmode=", "ssl=")
        url = url.replace("&channel_binding=require", "").replace("?channel_binding=require&", "?")
        return url


settings = Settings()
