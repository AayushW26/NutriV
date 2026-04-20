from pathlib import Path

import pandas as pd

from services.ingestion.config import load_config
from services.ingestion.db import bulk_insert_food_items


COLUMN_ALIASES = {
    "name": ["recipe", "name", "dish", "food"],
    "calories_kcal": ["energy", "energy_kcal", "calories", "kcal"],
    "protein_g": ["protein", "protein_g"],
    "carbs_g": ["carbohydrate", "carbs", "carbohydrates", "carbohydrates_g"],
    "fat_g": ["fat", "fat_g", "total_fat"],
    "fiber_g": ["fiber", "dietary_fiber", "fibre"],
    "sugar_g": ["sugars", "sugar", "sugar_g"],
    "sodium_mg": ["sodium", "sodium_mg"],
    "saturated_fat_g": ["saturated_fat", "saturated_fat_g"],
}


def _pick_column(columns: list[str], keys: list[str]) -> str | None:
    lower_cols = {col.lower(): col for col in columns}
    for key in keys:
        if key.lower() in lower_cols:
            return lower_cols[key.lower()]
    return None


def _load_dataframe(path: str) -> pd.DataFrame:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"INDB file not found: {file_path}")
    if file_path.suffix.lower() in {".xls", ".xlsx"}:
        return pd.read_excel(file_path)
    return pd.read_csv(file_path)


def ingest_indb() -> None:
    config = load_config()
    if not config.indb_path:
        raise ValueError("INDB_PATH is required")

    df = _load_dataframe(config.indb_path)
    columns = list(df.columns)

    name_col = _pick_column(columns, COLUMN_ALIASES["name"])
    if not name_col:
        raise ValueError("INDB ingestion requires a recipe/name column")

    mapped = {}
    for target, keys in COLUMN_ALIASES.items():
        if target == "name":
            continue
        mapped[target] = _pick_column(columns, keys)

    items = []
    for _, row in df.iterrows():
        name = row.get(name_col)
        if not isinstance(name, str) or not name.strip():
            continue

        items.append(
            {
                "name": name.strip(),
                "source": "indb",
                "calories_kcal": row.get(mapped["calories_kcal"]) if mapped["calories_kcal"] else None,
                "protein_g": row.get(mapped["protein_g"]) if mapped["protein_g"] else None,
                "carbs_g": row.get(mapped["carbs_g"]) if mapped["carbs_g"] else None,
                "fat_g": row.get(mapped["fat_g"]) if mapped["fat_g"] else None,
                "fiber_g": row.get(mapped["fiber_g"]) if mapped["fiber_g"] else None,
                "sugar_g": row.get(mapped["sugar_g"]) if mapped["sugar_g"] else None,
                "sodium_mg": row.get(mapped["sodium_mg"]) if mapped["sodium_mg"] else None,
                "saturated_fat_g": row.get(mapped["saturated_fat_g"]) if mapped["saturated_fat_g"] else None,
            }
        )

    inserted = bulk_insert_food_items(items)
    print(f"Inserted {inserted} INDB recipes")


if __name__ == "__main__":
    ingest_indb()
