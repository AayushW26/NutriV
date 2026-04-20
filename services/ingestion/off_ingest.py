import requests

from services.ingestion.config import load_config
from services.ingestion.db import bulk_insert_food_items


def fetch_off_item(barcode: str) -> dict:
    config = load_config()
    url = f"{config.off_base_url}/api/v2/product/{barcode}.json"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def ingest_off(barcode: str) -> None:
    if not barcode:
        raise ValueError("Barcode is required")
    payload = fetch_off_item(barcode)
    product = payload.get("product", {})
    nutriments = product.get("nutriments", {})

    item = {
        "name": product.get("product_name") or product.get("generic_name") or "Unknown item",
        "brand": product.get("brands"),
        "barcode": barcode,
        "serving_size_g": nutriments.get("serving_size"),
        "calories_kcal": nutriments.get("energy-kcal_100g"),
        "protein_g": nutriments.get("proteins_100g"),
        "carbs_g": nutriments.get("carbohydrates_100g"),
        "fat_g": nutriments.get("fat_100g"),
        "fiber_g": nutriments.get("fiber_100g"),
        "sugar_g": nutriments.get("sugars_100g"),
        "sodium_mg": nutriments.get("sodium_100g"),
        "saturated_fat_g": nutriments.get("saturated-fat_100g"),
        "ingredients": product.get("ingredients_text"),
        "source": "open_food_facts",
    }

    inserted = bulk_insert_food_items([item])
    print(f"Inserted {inserted} OFF item for barcode {barcode}")


if __name__ == "__main__":
    raise SystemExit("Provide a barcode argument when running this module")
