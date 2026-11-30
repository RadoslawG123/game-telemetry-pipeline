"""Application settings read from environment variables and the .env file."""

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

# Maximum time for establishing a database connection. Without it, a connection
# attempt to an unreachable database can wait for a very long time.
CONNECT_TIMEOUT_SECONDS = 5

class Settings(BaseSettings):
    """Database connection settings.

    Each field is read from the environment variable with the same name in upper
    case (e.g. postgres_user from POSTGRES_USER). When running locally, values come
    from the .env file in the current directory; real environment variables take
    precedence (e.g. the ones set by docker compose for a container).

    These are the same POSTGRES_* variables that docker compose uses to create the
    database, so the password is stored in one place only.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        # .env may contain variables for other tools; do not fail on them.
        extra="ignore",
    )

    postgres_user: str = Field(min_length=1)
    # SecretStr hides the value when the settings are printed or logged.
    postgres_password: SecretStr = Field(min_length=1)
    postgres_db: str = Field(min_length=1)
    # Defaults match the port published in compose.yaml. 127.0.0.1 rather than
    # "localhost": on Windows "localhost" is tried first as IPv6 (::1), where the
    # database does not listen, which adds about 2 seconds to every new connection.
    postgres_host: str = "127.0.0.1"
    postgres_port: int = 5432

    @property
    def database_url(self) -> URL:
        """Connection URL for SQLAlchemy with the psycopg 3 driver.

        URL.create escapes special characters in the password, and str(url)
        shows the password as "***". connect_timeout is passed to the driver.
        """
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
            query={"connect_timeout": str(CONNECT_TIMEOUT_SECONDS)},
        )


@lru_cache
def get_settings() -> Settings:
    """Read the settings once and reuse them (also usable as a FastAPI dependency)."""
    return Settings()