import mysql.connector

db_config = {
    "host": "localhost",
    "user": "root",
    "password": "WWWase@2006",
    "database": "NutriCheck"
}

try:
    connection = mysql.connector.connect(**db_config)
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(255) UNIQUE NOT NULL,
            age INT,
            weight_kg DECIMAL(5,2),
            height_cm DECIMAL(5,2),
            gender VARCHAR(16),
            activity_level VARCHAR(32),
            primary_goal VARCHAR(32),
            target_calories INT,
            target_protein INT,
            target_carbs INT,
            target_fat INT
        )
    """)
    print("Users table created successfully!")
except Exception as e:
    print(f"Error: {e}")
finally:
    if 'cursor' in locals(): cursor.close()
    if 'connection' in locals() and connection.is_connected(): connection.close()
