-- MySQL schema for Nutricheck Personalized Nutrition Assistant

CREATE TABLE IF NOT EXISTS users (
    id CHAR(36) PRIMARY KEY,
    email VARCHAR(255) UNIQUE,
    full_name VARCHAR(255) NOT NULL,
    age INT NOT NULL,
    sex VARCHAR(16) NOT NULL,
    height_cm DECIMAL(6, 2) NOT NULL,
    weight_kg DECIMAL(6, 2) NOT NULL,
    body_fat_pct DECIMAL(5, 2),
    activity_level VARCHAR(32) NOT NULL,
    goal VARCHAR(32) NOT NULL,
    bmr DECIMAL(10, 2),
    tdee DECIMAL(10, 2),
    calorie_target DECIMAL(10, 2),
    carbs_g DECIMAL(10, 2),
    protein_g DECIMAL(10, 2),
    fat_g DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS food_items (
    id CHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    brand VARCHAR(255),
    barcode VARCHAR(64),
    serving_size_g DECIMAL(10, 2),
    calories_kcal DECIMAL(10, 2),
    protein_g DECIMAL(10, 2),
    carbs_g DECIMAL(10, 2),
    fat_g DECIMAL(10, 2),
    fiber_g DECIMAL(10, 2),
    sugar_g DECIMAL(10, 2),
    sodium_mg DECIMAL(10, 2),
    saturated_fat_g DECIMAL(10, 2),
    ingredients TEXT,
    source VARCHAR(64) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX food_items_barcode_idx (barcode),
    INDEX food_items_name_idx (name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS meal_logs (
    id CHAR(36) PRIMARY KEY,
    user_id CHAR(36) NOT NULL,
    food_item_id CHAR(36) NOT NULL,
    consumed_at DATETIME NOT NULL,
    servings DECIMAL(6, 2) NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX meal_logs_user_idx (user_id),
    INDEX meal_logs_time_idx (consumed_at),
    CONSTRAINT fk_meal_logs_user FOREIGN KEY (user_id) REFERENCES users (id),
    CONSTRAINT fk_meal_logs_food FOREIGN KEY (food_item_id) REFERENCES food_items (id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS biometrics (
    id CHAR(36) PRIMARY KEY,
    user_id CHAR(36) NOT NULL,
    weight_kg DECIMAL(6, 2),
    sleep_hours DECIMAL(5, 2),
    active_calories DECIMAL(10, 2),
    resting_hr DECIMAL(6, 2),
    recorded_at DATETIME NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX biometrics_user_idx (user_id),
    INDEX biometrics_time_idx (recorded_at),
    CONSTRAINT fk_biometrics_user FOREIGN KEY (user_id) REFERENCES users (id)
) ENGINE=InnoDB;
