from sqlalchemy.engine import URL
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DB_HOST: str = 'localhost'
    DB_PORT: int = 5432
    DB_USER: str = 'postgres'
    DB_PASSWORD: str = ''
    DB_NAME: str = ''

    JWT_SECRET: str
    JWT_ALG: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_DAYS: int
    SESSION_COOKIE_NAME: str
    SESSION_EXPIRE_HOURS: int
    AUTH_CODE_EXPIRE_SECONDS: int = 600 # для PKCE

    model_config = SettingsConfigDict(env_file='.env')


settings = Settings()


def get_db_url():
    return URL.create(
        drivername='postgresql+asyncpg',
        username=settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database=settings.DB_NAME,
    )
