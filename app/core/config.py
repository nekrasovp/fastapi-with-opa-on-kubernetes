from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    OPA_SERVER_URL: str = "http://127.0.0.1:8181/v1/data/sample"
    OPA_HEALTH_URL: str = "http://127.0.0.1:8181/health?bundle=true"
    APP_NAME: str = "FastAPI with OPA"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000


settings = Settings()
