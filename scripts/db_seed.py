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


def seed_database() -> None:
    seed_sql = Path("db/seeds/seed_food_items.sql").read_text(encoding="utf-8")
    statements = [stmt.strip() for stmt in seed_sql.split(";") if stmt.strip()]

    config = get_mysql_config()
    with mysql.connector.connect(**config) as conn:
        with conn.cursor() as cur:
            for statement in statements:
                cur.execute(statement)
        conn.commit()

    print("Seed data inserted")


if __name__ == "__main__":
    seed_database()
