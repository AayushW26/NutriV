from math import floor
from typing import Optional

from services.assistant_api.additives import HARMFUL_INGREDIENTS


def _points_from_reference(value: Optional[float], reference: float, cap: int = 10) -> int:
    if value is None or reference <= 0:
        return 0
    return min(cap, int(floor(value / reference)))


def compute_inr_score(
    calories_kcal: Optional[float],
    sugar_g: Optional[float],
    saturated_fat_g: Optional[float],
    sodium_mg: Optional[float],
    fiber_g: Optional[float],
    protein_g: Optional[float],
    fv_pct: Optional[float] = None,
    nlm_pct: Optional[float] = None,
    is_liquid: bool = False,
) -> Optional[float]:
    if (
        calories_kcal is None
        and sugar_g is None
        and saturated_fat_g is None
        and sodium_mg is None
        and fiber_g is None
        and protein_g is None
    ):
        return None
    if is_liquid:
        energy_ref = 30
        sugar_ref = 6
        sat_fat_ref = 3
        sodium_ref = 100
        fv_ref = 5
        protein_ref = 1.5
        fiber_ref = None
        nlm_ref = None
    else:
        energy_ref = 400
        sugar_ref = 21
        sat_fat_ref = 5
        sodium_ref = 450
        fv_ref = 10
        protein_ref = 1.5
        fiber_ref = 3
        nlm_ref = 10

    negative_points = (
        _points_from_reference(calories_kcal, energy_ref)
        + _points_from_reference(sugar_g, sugar_ref)
        + _points_from_reference(saturated_fat_g, sat_fat_ref)
        + _points_from_reference(sodium_mg, sodium_ref)
    )

    if is_liquid:
        protein_cap = 7 if negative_points > 10 else 15
        fv_cap = 5 if negative_points > 10 else 10
        protein_points = min(_points_from_reference(protein_g, protein_ref), protein_cap)
        fv_points = min(_points_from_reference(fv_pct, fv_ref), fv_cap)
        positive_points = protein_points + fv_points
    else:
        protein_cap = 7 if negative_points > 20 else 15
        other_cap = 5 if negative_points > 20 else 10
        protein_points = min(_points_from_reference(protein_g, protein_ref), protein_cap)
        fv_points = min(_points_from_reference(fv_pct, fv_ref), other_cap)
        nlm_points = min(_points_from_reference(nlm_pct, nlm_ref or 1), other_cap)
        fiber_points = min(_points_from_reference(fiber_g, fiber_ref or 1), other_cap)
        positive_points = protein_points + fv_points + nlm_points + fiber_points

    raw_score = negative_points - positive_points

    if is_liquid:
        if raw_score <= 0:
            return 5.0
        if raw_score <= 2:
            return 4.5
        if raw_score <= 4:
            return 4.0
        if raw_score <= 6:
            return 3.5
        if raw_score <= 9:
            return 3.0
        if raw_score <= 12:
            return 2.5
        if raw_score <= 15:
            return 2.0
        if raw_score <= 18:
            return 1.5
        if raw_score <= 20:
            return 1.0
        return 0.5

    if raw_score <= -11:
        return 5.0
    if raw_score <= -7:
        return 4.5
    if raw_score <= -2:
        return 4.0
    if raw_score <= 2:
        return 3.5
    if raw_score <= 6:
        return 3.0
    if raw_score <= 11:
        return 2.5
    if raw_score <= 15:
        return 2.0
    if raw_score <= 20:
        return 1.5
    if raw_score <= 24:
        return 1.0
    return 0.5


def compute_additive_risk(ingredients: Optional[str]) -> Optional[float]:
    if not ingredients:
        return None
    text = ingredients.lower()
    hits = sum(1 for ingredient in HARMFUL_INGREDIENTS if ingredient in text)
    if hits == 0:
        return 0.0
    return round(min(1.0, hits / 5), 2)


def compute_psi_score(
    calories_kcal: Optional[float],
    protein_g: Optional[float],
    carbs_g: Optional[float],
    fat_g: Optional[float],
    target_protein_g: Optional[float],
    target_carbs_g: Optional[float],
    target_fat_g: Optional[float],
) -> Optional[float]:
    if calories_kcal is None or protein_g is None or carbs_g is None or fat_g is None:
        return None
    if not target_protein_g or not target_carbs_g or not target_fat_g:
        return None

    item_calories = (protein_g * 4) + (carbs_g * 4) + (fat_g * 9)
    if item_calories <= 0:
        return None

    item_protein_pct = (protein_g * 4) / item_calories
    item_carbs_pct = (carbs_g * 4) / item_calories
    item_fat_pct = (fat_g * 9) / item_calories

    target_calories = (target_protein_g * 4) + (target_carbs_g * 4) + (target_fat_g * 9)
    if target_calories <= 0:
        return None

    target_protein_pct = (target_protein_g * 4) / target_calories
    target_carbs_pct = (target_carbs_g * 4) / target_calories
    target_fat_pct = (target_fat_g * 9) / target_calories

    deviation = (
        abs(item_protein_pct - target_protein_pct)
        + abs(item_carbs_pct - target_carbs_pct)
        + abs(item_fat_pct - target_fat_pct)
    )
    psi = max(0.0, 100 - (deviation / 3) * 100)
    return round(psi, 2)
