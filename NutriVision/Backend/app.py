from datetime import datetime
import os
from urllib import error as urlerror
from urllib import request as urlrequest
from flask import Flask, request, jsonify
import mysql.connector
from flask_cors import CORS
import google.generativeai as genai
import json

app = Flask(__name__)
CORS(app)  # Enables communication between frontend and backend

# Optional AI model. App remains usable without paid APIs.
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
model = None
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)
    model = genai.GenerativeModel('gemini-2.0-flash')

# Update database connection to use connection pooling
db_config = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "WWWase@2006"),
    "database": os.getenv("DB_NAME", "NutriCheck")
}

_tables_ready = False
RAG_API_URL = os.getenv("RAG_API_URL", "http://127.0.0.1:8001/rag/query").strip()
OLLAMA_API_URL = os.getenv("OLLAMA_API_URL", "http://127.0.0.1:11434/api/generate").strip()
OLLAMA_CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3:latest").strip()


def ensure_tables():
    global _tables_ready
    if _tables_ready:
        return

    connection = get_db_connection()
    if not connection:
        return

    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(80) NOT NULL UNIQUE,
                age INT NULL,
                weight_kg FLOAT NULL,
                height_cm FLOAT NULL,
                gender VARCHAR(20) NULL,
                activity_level VARCHAR(40) NULL,
                primary_goal VARCHAR(40) NULL,
                target_calories FLOAT NULL,
                target_protein FLOAT NULL,
                target_carbs FLOAT NULL,
                target_fat FLOAT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS meal_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(80) NOT NULL,
                barcode VARCHAR(40) NULL,
                food_name VARCHAR(255) NOT NULL,
                servings FLOAT NOT NULL DEFAULT 1,
                calories FLOAT NOT NULL DEFAULT 0,
                protein FLOAT NOT NULL DEFAULT 0,
                carbs FLOAT NOT NULL DEFAULT 0,
                fat FLOAT NOT NULL DEFAULT 0,
                consumed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_meal_username_time (username, consumed_at)
            )
            """
        )
        connection.commit()
        _tables_ready = True
    except mysql.connector.Error as err:
        print(f"Table initialization error: {err}")
    finally:
        if 'cursor' in locals():
            cursor.close()
        if connection.is_connected():
            connection.close()


def normalize_product(product):
    if not product:
        return product

    carbohydrates = product.get("carbohydrates")
    product["carbs"] = carbohydrates if carbohydrates is not None else product.get("carbs")
    analysis_text = product.get("analysis") or ""
    allergen_text = product.get("allergen") or "Not specified"
    alternative_text = product.get("alternative") or "Not specified"

    lines = [
        f"Analysis: {analysis_text}" if analysis_text else "Analysis: Not available",
        f"Allergen: {allergen_text}",
        f"Alternative: {alternative_text}",
    ]
    product["ingredients_analysis"] = "\n".join(lines)
    return product


def safe_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def simple_chat_fallback(message, context=""):
    lowered = (message or "").lower()
    tip = "Choose foods with lower sugar and sodium, and higher fiber and protein for better satiety and metabolic health."

    if "protein" in lowered:
        tip = "Aim for protein in each meal (dal, eggs, paneer, fish, legumes) to support satiety and muscle maintenance."
    elif "weight" in lowered or "lose" in lowered:
        tip = "For fat loss, prioritize whole foods, maintain a modest calorie deficit, and keep protein intake high."
    elif "sugar" in lowered:
        tip = "Limit added sugars and sweetened drinks; prefer whole fruits and unsweetened options."
    elif "sodium" in lowered or "salt" in lowered:
        tip = "Reduce high-sodium packaged foods and balance meals with potassium-rich foods like fruits and vegetables."

    context_line = f"\nContext: {context}" if context else ""
    return f"{tip}{context_line}\n\nNote: Running in free local guidance mode (no external AI key configured)."


def get_ai_text(prompt):
    if not model:
        return None

    response = model.generate_content(prompt)
    if response and hasattr(response, 'text'):
        return response.text
    return None


def get_rag_answer(question, context=""):
    if not RAG_API_URL:
        return None

    payload = {
        "question": question,
        "context": context,
        "top_k": 5,
    }
    body = json.dumps(payload).encode("utf-8")
    req = urlrequest.Request(
        RAG_API_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlrequest.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8")
            data = json.loads(raw)
            answer = (data.get("answer") or "").strip()
            return answer or None
    except (urlerror.URLError, urlerror.HTTPError, TimeoutError, ValueError, OSError):
        return None


def extract_json_object(text):
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except (TypeError, ValueError):
        pass

    if not isinstance(text, str):
        return None

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None

    snippet = text[start:end + 1]
    try:
        parsed = json.loads(snippet)
        return parsed if isinstance(parsed, dict) else None
    except ValueError:
        return None


def get_ollama_meal_estimate(description):
    if not OLLAMA_API_URL or not OLLAMA_CHAT_MODEL:
        return None

    prompt = (
        "You are a nutrition parser. Convert user meal description into JSON only.\n"
        "Return exactly one JSON object with keys: meal_name, servings, calories, protein, carbs, fat, confidence.\n"
        "Rules:\n"
        "- servings, calories, protein, carbs, fat must be numbers.\n"
        "- confidence must be number between 0 and 1.\n"
        "- If uncertain, estimate using common Indian household serving assumptions.\n"
        f"Meal description: {description}"
    )
    payload = {
        "model": OLLAMA_CHAT_MODEL,
        "prompt": prompt,
        "stream": False,
        "format": "json",
    }

    body = json.dumps(payload).encode("utf-8")
    req = urlrequest.Request(
        OLLAMA_API_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlrequest.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            result = json.loads(raw)
            answer = result.get("response", "")
            return extract_json_object(answer)
    except (urlerror.URLError, urlerror.HTTPError, TimeoutError, ValueError, OSError):
        return None

def get_db_connection():
    try:
        connection = mysql.connector.connect(**db_config)
        return connection
    except mysql.connector.Error as err:
        print(f"Database connection error: {err}")
        return None

@app.route('/login', methods=['POST'])
def login():
    try:
        ensure_tables()
        data = request.json
        username = (data.get('username') or '').strip()
        if not username:
            return jsonify({"error": "Username provided is empty"}), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Check if user exists
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        
        # Auto-register if new user
        if not user:
            cursor.execute("INSERT INTO users (username) VALUES (%s)", (username,))
            connection.commit()
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()

        return jsonify({"success": True, "user": user}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'connection' in locals() and connection.is_connected(): connection.close()

@app.route('/update_profile', methods=['POST'])
def update_profile():
    try:
        ensure_tables()
        data = request.json
        username = (data.get("username") or '').strip()
        
        if not username:
            return jsonify({"error": "No username provided"}), 400

        connection = get_db_connection()
        cursor = connection.cursor()
        
        update_query = """
            UPDATE users SET
            age=%s, weight_kg=%s, height_cm=%s, gender=%s,
            activity_level=%s, primary_goal=%s, target_calories=%s, target_protein=%s, target_carbs=%s, target_fat=%s
            WHERE username=%s
        """
        cursor.execute(update_query, (
            data.get('age'), data.get('weight_kg'), data.get('height_cm'),
            data.get('gender'), data.get('activity_level'), data.get('primary_goal'),
            data.get('target_calories'), data.get('target_protein'), data.get('target_carbs'), data.get('target_fat'),
            username
        ))
        connection.commit()
        return jsonify({"success": True}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'connection' in locals() and connection.is_connected(): connection.close()

@app.route('/get_product', methods=['GET'])
def get_product():
    try:
        ensure_tables()
        barcode = request.args.get('barcode')
        print(f"Received barcode: {barcode}")  # Debug print
        
        if not barcode:
            return jsonify({"error": "No barcode provided"}), 400

        connection = get_db_connection()
        if not connection:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = connection.cursor(dictionary=True)
        
        # Updated query with proper column names
        query = """
            SELECT name, barcode, calories, protein, carbohydrates, 
                   fat, fiber, sugar, sodium, analysis, allergen, alternative
            FROM Food_Nutrients 
            WHERE barcode = %s
        """
        cursor.execute(query, (barcode,))
        product = cursor.fetchone()
        
        print(f"Query result: {product}")  # Debug print
        
        if product:
            return jsonify(normalize_product(product))
        else:
            return jsonify({"error": "Product not found"}), 404

    except mysql.connector.Error as err:
        print(f"Database error: {err}")  # Debug print
        return jsonify({"error": f"Database error: {str(err)}"}), 500
    except Exception as e:
        print(f"General error: {e}")  # Debug print
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals() and connection.is_connected():
            connection.close()

@app.route('/chat', methods=['POST'])
def chat():
    try:
        ensure_tables()
        data = request.json
        user_message = data.get('message')
        context = data.get('context', '')  # Get context if provided
        
        if not user_message:
            return jsonify({"error": "No message provided"}), 400

        rag_answer = get_rag_answer(user_message, context)
        if rag_answer:
            return jsonify({
                "success": True,
                "response": rag_answer,
                "status": 200,
                "source": "rag"
            })

        # Create prompt with context if available
        prompt = f"""As a nutrition expert, please provide advice about: {user_message}
        {context}
        Focus on providing evidence-based nutritional information and healthy eating recommendations."""

        answer = get_ai_text(prompt)
        if answer:
            return jsonify({
                "success": True,
                "response": answer,
                "status": 200
            })

        return jsonify({
            "success": True,
            "response": simple_chat_fallback(user_message, context),
            "status": 200
        })
            
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")  # For debugging
        return jsonify({
            "success": False,
            "error": f"Failed to process request: {str(e)}",
            "status": 500
        }), 500

@app.route('/search_product', methods=['POST'])
def search_product():
    try:
        ensure_tables()
        data = request.json
        product_name = (data.get('product') or '').strip()
        
        if not product_name:
            return jsonify({"error": "No product name provided"}), 400

        connection = get_db_connection()
        if connection:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT name, barcode, calories, protein, carbohydrates, fat, fiber, sugar, sodium, analysis, allergen, alternative
                FROM Food_Nutrients
                WHERE name LIKE %s
                ORDER BY name ASC
                LIMIT 1
                """,
                (f"%{product_name}%",)
            )
            product = cursor.fetchone()
            if product:
                item = normalize_product(product)
                return jsonify({
                    "name": item.get("name"),
                    "barcode": item.get("barcode"),
                    "calories": safe_float(item.get("calories")),
                    "protein": safe_float(item.get("protein")),
                    "carbohydrates": safe_float(item.get("carbohydrates")),
                    "fat": safe_float(item.get("fat")),
                    "fiber": safe_float(item.get("fiber")),
                    "sugar": safe_float(item.get("sugar")),
                    "sodium": safe_float(item.get("sodium")),
                    "ingredients": [],
                    "analysis": item.get("ingredients_analysis", ""),
                    "source": "database"
                })

        # Fallback prompt to include ingredients
        prompt = f"""Analyze the nutritional content and ingredients of {product_name} and provide the following information in JSON format:
        - calories (in kcal)
        - protein (in g)
        - carbohydrates (in g)
        - fat (in g)
        - saturated_fat (in g)
        - fiber (in g)
        - sugar (in g)
        - sodium (in mg)
        - ingredients (as an array of objects with 'name' and 'category' properties)
        
        For ingredients, categorize them as:
        - Main ingredients
        - Additives
        - Preservatives
        - Vitamins and minerals
        Return only the JSON object with these values."""

        ai_text = get_ai_text(prompt)
        
        if ai_text:
            try:
                json_str = ai_text.strip('`').replace('json\n', '').replace('\n', '')
                nutrients = json.loads(json_str)
                
                # Add analysis for both nutrients and ingredients
                analysis_prompt = f"""Analyze the following for {product_name}:
                1. Nutritional values:
                Calories: {nutrients.get('calories')} kcal
                Sugar: {nutrients.get('sugar')}g
                Sodium: {nutrients.get('sodium')}mg
                Fat: {nutrients.get('fat')}g
                Saturated Fat: {nutrients.get('saturated_fat')}g
                
                2. Ingredients composition:
                {json.dumps(nutrients.get('ingredients', []), indent=2)}
                
                Provide analysis based on:
                - FSSAI guidelines for nutrients
                - Presence of artificial additives and preservatives
                - Overall healthiness of ingredients"""
                
                analysis_text = get_ai_text(analysis_prompt)
                nutrients['analysis'] = analysis_text if analysis_text else ''
                
                return jsonify(nutrients)
            except json.JSONDecodeError:
                return jsonify({"error": "Failed to parse nutrition data"}), 500

        return jsonify({
            "name": product_name,
            "calories": 0,
            "protein": 0,
            "carbohydrates": 0,
            "fat": 0,
            "fiber": 0,
            "sugar": 0,
            "sodium": 0,
            "ingredients": [],
            "analysis": "No matching product found locally and no external AI key configured.",
            "source": "free_local_mode"
        })
            
    except Exception as e:
        print(f"Error in search_product endpoint: {str(e)}")
        return jsonify({
            "error": f"Failed to process request: {str(e)}",
            "status": 500
        }), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals() and connection and connection.is_connected():
            connection.close()


@app.route('/log_meal', methods=['POST'])
def log_meal():
    try:
        ensure_tables()
        data = request.json or {}
        username = (data.get('username') or '').strip()
        barcode = (data.get('barcode') or '').strip() or None
        servings = safe_float(data.get('servings'), 1.0)
        consumed_at = data.get('consumed_at')

        if not username:
            return jsonify({"error": "No username provided"}), 400
        if servings <= 0:
            return jsonify({"error": "Servings must be greater than 0"}), 400

        connection = get_db_connection()
        if not connection:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = connection.cursor(dictionary=True)
        product = None
        if barcode:
            cursor.execute(
                """
                SELECT name, barcode, calories, protein, carbohydrates, fat
                FROM Food_Nutrients WHERE barcode = %s
                """,
                (barcode,)
            )
            product = cursor.fetchone()

        if not product:
            food_name = (data.get('food_name') or '').strip() or 'Unknown food'
            product = {
                "name": food_name,
                "barcode": barcode,
                "calories": safe_float(data.get('calories')),
                "protein": safe_float(data.get('protein')),
                "carbohydrates": safe_float(data.get('carbs')),
                "fat": safe_float(data.get('fat')),
            }

        timestamp = datetime.utcnow()
        if consumed_at:
            try:
                timestamp = datetime.fromisoformat(consumed_at)
            except ValueError:
                pass

        cursor.execute(
            """
            INSERT INTO meal_logs (username, barcode, food_name, servings, calories, protein, carbs, fat, consumed_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                username,
                product.get("barcode"),
                product.get("name") or 'Unknown food',
                servings,
                safe_float(product.get("calories")) * servings,
                safe_float(product.get("protein")) * servings,
                safe_float(product.get("carbohydrates")) * servings,
                safe_float(product.get("fat")) * servings,
                timestamp,
            )
        )
        connection.commit()

        return jsonify({"success": True, "message": "Meal logged successfully"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to log meal: {str(e)}"}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals() and connection and connection.is_connected():
            connection.close()


@app.route('/daily_summary', methods=['GET'])
def daily_summary():
    try:
        ensure_tables()
        username = (request.args.get('username') or '').strip()
        if not username:
            return jsonify({"error": "No username provided"}), 400

        connection = get_db_connection()
        if not connection:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT
                COALESCE(SUM(calories), 0) AS calories,
                COALESCE(SUM(protein), 0) AS protein,
                COALESCE(SUM(carbs), 0) AS carbs,
                COALESCE(SUM(fat), 0) AS fat,
                COUNT(*) AS items_logged
            FROM meal_logs
            WHERE username = %s AND DATE(consumed_at) = CURDATE()
            """,
            (username,)
        )
        totals = cursor.fetchone() or {}

        cursor.execute(
            """
            SELECT target_calories, target_protein, target_carbs, target_fat
            FROM users WHERE username = %s
            """,
            (username,)
        )
        targets = cursor.fetchone() or {}

        return jsonify({
            "success": True,
            "totals": {
                "calories": round(safe_float(totals.get("calories")), 2),
                "protein": round(safe_float(totals.get("protein")), 2),
                "carbs": round(safe_float(totals.get("carbs")), 2),
                "fat": round(safe_float(totals.get("fat")), 2),
                "items_logged": int(totals.get("items_logged") or 0),
            },
            "targets": {
                "calories": round(safe_float(targets.get("target_calories")), 2),
                "protein": round(safe_float(targets.get("target_protein")), 2),
                "carbs": round(safe_float(targets.get("target_carbs")), 2),
                "fat": round(safe_float(targets.get("target_fat")), 2),
            }
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch summary: {str(e)}"}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals() and connection and connection.is_connected():
            connection.close()


@app.route('/meal_history', methods=['GET'])
def meal_history():
    try:
        ensure_tables()
        username = (request.args.get('username') or '').strip()
        limit = int(request.args.get('limit', 10))
        limit = max(1, min(limit, 50))

        if not username:
            return jsonify({"error": "No username provided"}), 400

        connection = get_db_connection()
        if not connection:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id, food_name, barcode, servings, calories, protein, carbs, fat, consumed_at
            FROM meal_logs
            WHERE username = %s
            ORDER BY consumed_at DESC
            LIMIT %s
            """,
            (username, limit)
        )
        rows = cursor.fetchall() or []

        return jsonify({"success": True, "items": rows}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch meal history: {str(e)}"}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals() and connection and connection.is_connected():
            connection.close()


@app.route('/delete_meal', methods=['POST'])
def delete_meal():
    try:
        ensure_tables()
        data = request.json or {}
        username = (data.get('username') or '').strip()
        meal_id = data.get('meal_id')

        if not username:
            return jsonify({"error": "No username provided"}), 400
        if meal_id is None:
            return jsonify({"error": "No meal_id provided"}), 400

        connection = get_db_connection()
        if not connection:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = connection.cursor()
        cursor.execute(
            """
            DELETE FROM meal_logs
            WHERE id = %s AND username = %s
            """,
            (meal_id, username)
        )
        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({"error": "Meal not found"}), 404

        return jsonify({"success": True, "message": "Meal deleted successfully"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to delete meal: {str(e)}"}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals() and connection and connection.is_connected():
            connection.close()


@app.route('/meal_autofill', methods=['POST'])
def meal_autofill():
    try:
        payload = request.json or {}
        description = (payload.get('description') or '').strip()
        if not description:
            return jsonify({"error": "Meal description is required"}), 400

        estimate = get_ollama_meal_estimate(description)
        if not estimate:
            return jsonify({"error": "Could not generate meal estimate from Ollama"}), 502

        meal_name = (estimate.get("meal_name") or "Custom Meal").strip() if isinstance(estimate.get("meal_name"), str) else "Custom Meal"
        servings = max(0.25, safe_float(estimate.get("servings"), 1.0))

        response = {
            "success": True,
            "meal_name": meal_name,
            "servings": round(servings, 2),
            "calories": round(max(0.0, safe_float(estimate.get("calories"), 0.0)), 2),
            "protein": round(max(0.0, safe_float(estimate.get("protein"), 0.0)), 2),
            "carbs": round(max(0.0, safe_float(estimate.get("carbs"), 0.0)), 2),
            "fat": round(max(0.0, safe_float(estimate.get("fat"), 0.0)), 2),
            "confidence": round(max(0.0, min(1.0, safe_float(estimate.get("confidence"), 0.6))), 2),
            "source": "ollama"
        }
        return jsonify(response), 200
    except Exception as e:
        return jsonify({"error": f"Failed to autofill meal: {str(e)}"}), 500


@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "ok",
        "database": db_config.get("database"),
        "free_mode": model is None
    })

if __name__ == '__main__':
    app.run(debug=True)
