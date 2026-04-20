import glob
from os import getenv
from pathlib import Path

import mysql.connector


def get_mysql_config() -> dict:
    return {
        "host": getenv("NUTRICHECK_MYSQL_HOST", "localhost"),
        "user": getenv("NUTRICHECK_MYSQL_USER", "root"),
        "password": getenv("NUTRICHECK_MYSQL_PASSWORD", ""),
        "database": getenv("NUTRICHECK_MYSQL_DATABASE", "nutricheck"),
        "port": int(getenv("NUTRICHECK_MYSQL_PORT", "3306")),
    }


def apply_migrations() -> None:
    migrations = sorted(glob.glob("db/migrations/*.sql"))
    if not migrations:
        raise SystemExit("No migrations found")

    config = get_mysql_config()
    with mysql.connector.connect(**config) as conn:
        with conn.cursor() as cur:
            for migration in migrations:
                sql = Path(migration).read_text(encoding="utf-8")
                statements = [stmt.strip() for stmt in sql.split(";") if stmt.strip()]
                for statement in statements:
                    cur.execute(statement)
        conn.commit()

    print(f"Applied {len(migrations)} migrations")


if __name__ == "__main__":
    apply_migrations()
