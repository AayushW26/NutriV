from os import getenv
from typing import Optional
from uuid import uuid4

import mysql.connector


def insert_user(
    user_id: str,
    email: Optional[str],
    full_name: str,
    age: int,
    sex: str,
    height_cm: float,
    weight_kg: float,
    body_fat_pct: Optional[float],
    activity_level: str,
    goal: str,
    bmr: float,
    tdee: float,
    calorie_target: float,
    carbs_g: float,
    protein_g: float,
    fat_g: float,
) -> None:
    query = """
        INSERT INTO users (
            id, email, full_name, age, sex, height_cm, weight_kg, body_fat_pct,
            activity_level, goal, bmr, tdee, calorie_target, carbs_g, protein_g, fat_g
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s,
            %s, %s, %s
        )
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (
                    user_id,
                    email,
                    full_name,
                    age,
                    sex,
                    height_cm,
                    weight_kg,
                    body_fat_pct,
                    activity_level,
                    goal,
                    bmr,
                    tdee,
                    calorie_target,
                    carbs_g,
                    protein_g,
                    fat_g,
                ),
            )
        conn.commit()


def fetch_user(user_id: str) -> Optional[dict]:
    query = """
        SELECT id, email, full_name, age, sex, height_cm, weight_kg, body_fat_pct,
               activity_level, goal, bmr, tdee, calorie_target, carbs_g, protein_g, fat_g
        FROM users
        WHERE id = %s
    """
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute(query, (user_id,))
            return cur.fetchone()


def fetch_food_by_barcode(barcode: str) -> Optional[dict]:
    query = """
        SELECT name, brand, barcode, calories_kcal, protein_g, carbs_g, fat_g,
               fiber_g, sugar_g, sodium_mg, saturated_fat_g, ingredients, source
        FROM food_items
        WHERE barcode = %s
        LIMIT 1
    """
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute(query, (barcode,))
            return cur.fetchone()


def fetch_food_by_name(query: str) -> Optional[dict]:
    sql = """
        SELECT name, brand, barcode, calories_kcal, protein_g, carbs_g, fat_g,
               fiber_g, sugar_g, sodium_mg, saturated_fat_g, ingredients, source
        FROM food_items
        WHERE name LIKE %s
        ORDER BY name
        LIMIT 1
    """
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute(sql, (f"%{query}%",))
            return cur.fetchone()


def insert_food_item(
    item_id: str,
    name: str,
    source: str,
    brand: Optional[str] = None,
    barcode: Optional[str] = None,
    serving_size_g: Optional[float] = None,
    calories_kcal: Optional[float] = None,
    protein_g: Optional[float] = None,
    carbs_g: Optional[float] = None,
    fat_g: Optional[float] = None,
    fiber_g: Optional[float] = None,
    sugar_g: Optional[float] = None,
    sodium_mg: Optional[float] = None,
    saturated_fat_g: Optional[float] = None,
    ingredients: Optional[str] = None,
) -> None:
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
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (
                    item_id,
                    name,
                    brand,
                    barcode,
                    serving_size_g,
                    calories_kcal,
                    protein_g,
                    carbs_g,
                    fat_g,
                    fiber_g,
                    sugar_g,
                    sodium_mg,
                    saturated_fat_g,
                    ingredients,
                    source,
                ),
            )
        conn.commit()


def insert_meal_log(
    user_id: str,
    food_item_id: str,
    consumed_at: str,
    servings: float,
) -> str:
    log_id = str(uuid4())
    query = """
        INSERT INTO meal_logs (id, user_id, food_item_id, consumed_at, servings)
        VALUES (%s, %s, %s, %s, %s)
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (log_id, user_id, food_item_id, consumed_at, servings),
            )
        conn.commit()
    return log_id


def fetch_food_id_by_barcode(barcode: str) -> Optional[str]:
    query = """
        SELECT id
        FROM food_items
        WHERE barcode = %s
        LIMIT 1
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (barcode,))
            row = cur.fetchone()
            return row[0] if row else None


def fetch_food_id_by_name(name: str) -> Optional[str]:
    query = """
        SELECT id
        FROM food_items
        WHERE name LIKE %s
        ORDER BY name
        LIMIT 1
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (f"%{name}%",))
            row = cur.fetchone()
            return row[0] if row else None


def fetch_daily_totals(user_id: str) -> dict:
    query = """
        SELECT
            COALESCE(SUM(fi.calories_kcal * ml.servings), 0) AS calories,
            COALESCE(SUM(fi.protein_g * ml.servings), 0) AS protein_g,
            COALESCE(SUM(fi.carbs_g * ml.servings), 0) AS carbs_g,
            COALESCE(SUM(fi.fat_g * ml.servings), 0) AS fat_g
        FROM meal_logs ml
        JOIN food_items fi ON fi.id = ml.food_item_id
        WHERE ml.user_id = %s
          AND DATE(ml.consumed_at) = CURDATE()
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (user_id,))
            row = cur.fetchone()
            if not row:
                return {"calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0}
            return {
                "calories": float(row[0] or 0),
                "protein_g": float(row[1] or 0),
                "carbs_g": float(row[2] or 0),
                "fat_g": float(row[3] or 0),
            }


def get_connection() -> mysql.connector.MySQLConnection:
    config = {
        "host": getenv("NUTRICHECK_MYSQL_HOST", "localhost"),
        "user": getenv("NUTRICHECK_MYSQL_USER", "root"),
        "password": getenv("NUTRICHECK_MYSQL_PASSWORD", ""),
        "database": getenv("NUTRICHECK_MYSQL_DATABASE", "nutricheck"),
        "port": int(getenv("NUTRICHECK_MYSQL_PORT", "3306")),
    }
    return mysql.connector.connect(**config)
