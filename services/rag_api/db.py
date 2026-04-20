from dataclasses import dataclass
from os import getenv

import psycopg


@dataclass(frozen=True)
class DbConfig:
    dsn: str


def load_db_config() -> DbConfig:
    return DbConfig(dsn=getenv("NUTRICHECK_PG_DSN", ""))


def get_connection() -> psycopg.Connection:
    config = load_db_config()
    if not config.dsn:
        raise ValueError("NUTRICHECK_PG_DSN is not set")
    return psycopg.connect(config.dsn)
