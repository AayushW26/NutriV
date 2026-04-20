from os import getenv
from typing import Iterable
from uuid import uuid4

import mysql.connector


def bulk_insert_food_items(items: Iterable[dict]) -> int:
    query = """
        INSERT INTO food_items (
            id, name, brand, barcode, serving_size_g, calories_kcal, protein_g, carbs_g, fat_g,
            fiber_g, sugar_g, sodium_mg, saturated_fat_g, ingredients, source
        )
        VALUES (
            %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s,
            %s, %s, %s
        )
    """
    rows = []
    for item in items:
        rows.append(
            (
                str(item.get("id") or uuid4()),
                item.get("name"),
                item.get("brand"),
                item.get("barcode"),
                item.get("serving_size_g"),
                item.get("calories_kcal"),
                item.get("protein_g"),
                item.get("carbs_g"),
                item.get("fat_g"),
                item.get("fiber_g"),
                item.get("sugar_g"),
                item.get("sodium_mg"),
                item.get("saturated_fat_g"),
                item.get("ingredients"),
                item.get("source"),
            )
        )

    if not rows:
        return 0

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(query, rows)
        conn.commit()

    return len(rows)


def get_connection() -> mysql.connector.MySQLConnection:
    config = {
        "host": getenv("NUTRICHECK_MYSQL_HOST", "localhost"),
        "user": getenv("NUTRICHECK_MYSQL_USER", "root"),
        "password": getenv("NUTRICHECK_MYSQL_PASSWORD", ""),
        "database": getenv("NUTRICHECK_MYSQL_DATABASE", "nutricheck"),
        "port": int(getenv("NUTRICHECK_MYSQL_PORT", "3306")),
    }
    return mysql.connector.connect(**config)
