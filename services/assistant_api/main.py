from enum import Enum
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, confloat

from services.assistant_api import db
from services.assistant_api.scoring import (
    compute_additive_risk,
    compute_inr_score,
    compute_psi_score,
)

app = FastAPI(title="Nutricheck Assistant API", version="0.1.0")


class Sex(str, Enum):
    male = "male"
    female = "female"


class ActivityLevel(str, Enum):
    sedentary = "sedentary"
    lightly_active = "lightly_active"
    moderately_active = "moderately_active"
    very_active = "very_active"
    extra_active = "extra_active"


class Goal(str, Enum):
    loss = "loss"
    maintenance = "maintenance"
    gain = "gain"


class NutritionInput(BaseModel):
    age: int = Field(..., ge=10, le=110)
    height_cm: confloat(gt=0) = Field(..., description="Height in centimeters")
    weight_kg: confloat(gt=0) = Field(..., description="Weight in kilograms")
    sex: Sex
    activity_level: ActivityLevel
    goal: Goal
    body_fat_pct: Optional[confloat(ge=2, le=75)] = Field(
        default=None,
        description="Body fat percentage, used for Katch-McArdle if provided",
    )
    deficit_pct: Optional[confloat(gt=0, lt=0.30)] = Field(
        default=None,
        description="Optional override for deficit (0.10-0.25 recommended)",
    )
    surplus_pct: Optional[confloat(gt=0, lt=0.30)] = Field(
        default=None,
        description="Optional override for surplus (0.10-0.20 recommended)",
    )


class MacroTargets(BaseModel):
    calories: float
    carbs_g: float
    protein_g: float
    fat_g: float
    carbs_pct: float
    protein_pct: float
    fat_pct: float


class NutritionOutput(BaseModel):
    bmr: float
    bmr_method: str
    tdee: float
    calorie_target: float
    macros: MacroTargets


class UserProfileInput(BaseModel):
    full_name: str
    email: Optional[str] = None
    age: int = Field(..., ge=10, le=110)
    height_cm: confloat(gt=0) = Field(..., description="Height in centimeters")
    weight_kg: confloat(gt=0) = Field(..., description="Weight in kilograms")
    sex: Sex
    activity_level: ActivityLevel
    goal: Goal
    body_fat_pct: Optional[confloat(ge=2, le=75)] = Field(
        default=None,
        description="Body fat percentage, used for Katch-McArdle if provided",
    )
    deficit_pct: Optional[confloat(gt=0, lt=0.30)] = Field(
        default=None,
        description="Optional override for deficit (0.10-0.25 recommended)",
    )
    surplus_pct: Optional[confloat(gt=0, lt=0.30)] = Field(
        default=None,
        description="Optional override for surplus (0.10-0.20 recommended)",
    )


class UserProfileOutput(BaseModel):
    id: str
    full_name: str
    email: Optional[str]
    targets: NutritionOutput


class FoodLookupRequest(BaseModel):
    barcode: Optional[str] = None
    query: Optional[str] = None
    user_id: Optional[str] = None
    is_liquid: bool = False
    fv_pct: Optional[float] = None
    nlm_pct: Optional[float] = None


class FoodItem(BaseModel):
    name: str
    brand: Optional[str] = None
    barcode: Optional[str] = None
    calories_kcal: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None
    fiber_g: Optional[float] = None
    sugar_g: Optional[float] = None
    sodium_mg: Optional[float] = None
    saturated_fat_g: Optional[float] = None
    ingredients: Optional[str] = None
    source: str


class FoodScores(BaseModel):
    inr_score: Optional[float] = None
    additive_risk_index: Optional[float] = None
    psi_score: Optional[float] = None


class FoodLookupResponse(BaseModel):
    item: FoodItem
    scores: FoodScores


class FoodItemInput(BaseModel):
    name: str
    source: str = Field(default="manual")
    brand: Optional[str] = None
    barcode: Optional[str] = None
    serving_size_g: Optional[float] = None
    calories_kcal: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None
    fiber_g: Optional[float] = None
    sugar_g: Optional[float] = None
    sodium_mg: Optional[float] = None
    saturated_fat_g: Optional[float] = None
    ingredients: Optional[str] = None


class MealLogInput(BaseModel):
    user_id: str
    barcode: Optional[str] = None
    food_name: Optional[str] = None
    servings: float = Field(default=1, gt=0)
    consumed_at: Optional[str] = None


class MealSummary(BaseModel):
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    remaining_calories: float
    remaining_protein_g: float
    remaining_carbs_g: float
    remaining_fat_g: float


ACTIVITY_MULTIPLIERS = {
    ActivityLevel.sedentary: 1.2,
    ActivityLevel.lightly_active: 1.375,
    ActivityLevel.moderately_active: 1.55,
    ActivityLevel.very_active: 1.725,
    ActivityLevel.extra_active: 1.9,
}



def mifflin_st_jeor_bmr(weight_kg: float, height_cm: float, age: int, sex: Sex) -> float:
    base = (10 * weight_kg) + (6.25 * height_cm) - (5 * age)
    if sex == Sex.male:
        base += 5
    else:
        base -= 161
    # Apply 10% reduction for Indian phenotype per ICMR-NIN guidance
    return base * 0.90


def katch_mcardle_bmr(weight_kg: float, body_fat_pct: float) -> float:
    lean_body_mass = weight_kg * (1 - (body_fat_pct / 100))
    return 370 + (21.6 * lean_body_mass)


def select_macro_split(goal: Goal) -> tuple[float, float, float]:
    if goal == Goal.loss:
        return 0.45, 0.30, 0.25
    if goal == Goal.gain:
        return 0.525, 0.275, 0.225
    return 0.55, 0.175, 0.275


def apply_goal_calories(tdee: float, goal: Goal, deficit_pct: Optional[float], surplus_pct: Optional[float]) -> float:
    if goal == Goal.loss:
        pct = deficit_pct if deficit_pct is not None else 0.15
        return tdee * (1 - pct)
    if goal == Goal.gain:
        pct = surplus_pct if surplus_pct is not None else 0.15
        return tdee * (1 + pct)
    return tdee


def calculate_macros(calorie_target: float, carbs_pct: float, protein_pct: float, fat_pct: float) -> MacroTargets:
    carbs_cal = calorie_target * carbs_pct
    protein_cal = calorie_target * protein_pct
    fat_cal = calorie_target * fat_pct

    return MacroTargets(
        calories=round(calorie_target, 2),
        carbs_g=round(carbs_cal / 4, 2),
        protein_g=round(protein_cal / 4, 2),
        fat_g=round(fat_cal / 9, 2),
        carbs_pct=carbs_pct,
        protein_pct=protein_pct,
        fat_pct=fat_pct,
    )


def build_nutrition_output(payload: NutritionInput) -> NutritionOutput:
    if payload.body_fat_pct is not None:
        bmr = katch_mcardle_bmr(payload.weight_kg, payload.body_fat_pct)
        bmr_method = "katch_mcardle"
    else:
        bmr = mifflin_st_jeor_bmr(payload.weight_kg, payload.height_cm, payload.age, payload.sex)
        bmr_method = "mifflin_st_jeor_adjusted"

    tdee = bmr * ACTIVITY_MULTIPLIERS[payload.activity_level]
    calorie_target = apply_goal_calories(tdee, payload.goal, payload.deficit_pct, payload.surplus_pct)
    carbs_pct, protein_pct, fat_pct = select_macro_split(payload.goal)
    macros = calculate_macros(calorie_target, carbs_pct, protein_pct, fat_pct)

    return NutritionOutput(
        bmr=round(bmr, 2),
        bmr_method=bmr_method,
        tdee=round(tdee, 2),
        calorie_target=round(calorie_target, 2),
        macros=macros,
    )


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/compute/nutrition-targets", response_model=NutritionOutput)
def compute_targets(payload: NutritionInput) -> NutritionOutput:
    return build_nutrition_output(payload)


@app.post("/users", response_model=UserProfileOutput)
def create_user(profile: UserProfileInput) -> UserProfileOutput:
    targets = build_nutrition_output(NutritionInput(**profile.model_dump()))
    user_id = str(uuid4())
    user = UserProfileOutput(
        id=user_id,
        full_name=profile.full_name,
        email=profile.email,
        targets=targets,
    )
    try:
        db.insert_user(
            user_id=user_id,
            email=profile.email,
            full_name=profile.full_name,
            age=profile.age,
            sex=profile.sex.value,
            height_cm=float(profile.height_cm),
            weight_kg=float(profile.weight_kg),
            body_fat_pct=float(profile.body_fat_pct) if profile.body_fat_pct is not None else None,
            activity_level=profile.activity_level.value,
            goal=profile.goal.value,
            bmr=targets.bmr,
            tdee=targets.tdee,
            calorie_target=targets.calorie_target,
            carbs_g=targets.macros.carbs_g,
            protein_g=targets.macros.protein_g,
            fat_g=targets.macros.fat_g,
        )
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return user


@app.get("/users/{user_id}", response_model=UserProfileOutput)
def get_user(user_id: str) -> UserProfileOutput:
    try:
        record = db.fetch_user(str(UUID(user_id)))
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    if not record:
        raise HTTPException(status_code=404, detail="User not found")

    targets = NutritionOutput(
        bmr=float(record["bmr"]),
        bmr_method="stored",
        tdee=float(record["tdee"]),
        calorie_target=float(record["calorie_target"]),
        macros=MacroTargets(
            calories=float(record["calorie_target"]),
            carbs_g=float(record["carbs_g"]),
            protein_g=float(record["protein_g"]),
            fat_g=float(record["fat_g"]),
            carbs_pct=0.0,
            protein_pct=0.0,
            fat_pct=0.0,
        ),
    )
    return UserProfileOutput(
        id=str(record["id"]),
        full_name=record["full_name"],
        email=record["email"],
        targets=targets,
    )


@app.post("/food/lookup", response_model=FoodLookupResponse)
def food_lookup(request: FoodLookupRequest) -> FoodLookupResponse:
    if not request.barcode and not request.query:
        raise HTTPException(status_code=400, detail="Provide barcode or query")
    try:
        record = None
        if request.barcode:
            record = db.fetch_food_by_barcode(request.barcode)
        if not record and request.query:
            record = db.fetch_food_by_name(request.query)
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    if record:
        item = FoodItem(**record)
    else:
        item = FoodItem(
            name=request.query or "Unknown item",
            barcode=request.barcode,
            source="cache_miss",
        )

    user_targets = None
    daily_totals = None
    if request.user_id:
        try:
            user_id = str(UUID(request.user_id))
            user_targets = db.fetch_user(user_id)
            daily_totals = db.fetch_daily_totals(user_id)
        except ValueError:
            user_targets = None
            daily_totals = None

    scores = FoodScores(
        inr_score=compute_inr_score(
            calories_kcal=item.calories_kcal,
            sugar_g=item.sugar_g,
            saturated_fat_g=item.saturated_fat_g,
            sodium_mg=item.sodium_mg,
            fiber_g=item.fiber_g,
            protein_g=item.protein_g,
            fv_pct=request.fv_pct,
            nlm_pct=request.nlm_pct,
            is_liquid=request.is_liquid,
        ),
        additive_risk_index=compute_additive_risk(item.ingredients),
        psi_score=compute_psi_score(
            calories_kcal=item.calories_kcal,
            protein_g=item.protein_g,
            carbs_g=item.carbs_g,
            fat_g=item.fat_g,
            target_protein_g=(
                (user_targets.get("protein_g") - daily_totals.get("protein_g"))
                if user_targets and daily_totals
                else None
            ),
            target_carbs_g=(
                (user_targets.get("carbs_g") - daily_totals.get("carbs_g"))
                if user_targets and daily_totals
                else None
            ),
            target_fat_g=(
                (user_targets.get("fat_g") - daily_totals.get("fat_g"))
                if user_targets and daily_totals
                else None
            ),
        ),
    )
    return FoodLookupResponse(item=item, scores=scores)


@app.post("/food/items", response_model=FoodItem)
def create_food_item(payload: FoodItemInput) -> FoodItem:
    item_id = str(uuid4())
    try:
        db.insert_food_item(
            item_id=item_id,
            name=payload.name,
            source=payload.source,
            brand=payload.brand,
            barcode=payload.barcode,
            serving_size_g=payload.serving_size_g,
            calories_kcal=payload.calories_kcal,
            protein_g=payload.protein_g,
            carbs_g=payload.carbs_g,
            fat_g=payload.fat_g,
            fiber_g=payload.fiber_g,
            sugar_g=payload.sugar_g,
            sodium_mg=payload.sodium_mg,
            saturated_fat_g=payload.saturated_fat_g,
            ingredients=payload.ingredients,
        )
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return FoodItem(
        name=payload.name,
        brand=payload.brand,
        barcode=payload.barcode,
        calories_kcal=payload.calories_kcal,
        protein_g=payload.protein_g,
        carbs_g=payload.carbs_g,
        fat_g=payload.fat_g,
        fiber_g=payload.fiber_g,
        sugar_g=payload.sugar_g,
        sodium_mg=payload.sodium_mg,
        saturated_fat_g=payload.saturated_fat_g,
        ingredients=payload.ingredients,
        source=payload.source,
    )


@app.post("/meals/log", response_model=dict)
def log_meal(payload: MealLogInput) -> dict:
    if not payload.barcode and not payload.food_name:
        raise HTTPException(status_code=400, detail="Provide barcode or food name")

    try:
        user_id = str(UUID(payload.user_id))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid user_id") from exc

    food_id = None
    if payload.barcode:
        food_id = db.fetch_food_id_by_barcode(payload.barcode)
    if not food_id and payload.food_name:
        food_id = db.fetch_food_id_by_name(payload.food_name)

    if not food_id:
        raise HTTPException(status_code=404, detail="Food item not found")

    consumed_at = payload.consumed_at or datetime.now(timezone.utc).isoformat()
    log_id = db.insert_meal_log(
        user_id=user_id,
        food_item_id=food_id,
        consumed_at=consumed_at,
        servings=payload.servings,
    )
    return {"id": str(log_id)}


@app.get("/meals/summary/{user_id}", response_model=MealSummary)
def meal_summary(user_id: str) -> MealSummary:
    try:
        record = db.fetch_user(str(UUID(user_id)))
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    if not record:
        raise HTTPException(status_code=404, detail="User not found")

    totals = db.fetch_daily_totals(str(UUID(user_id)))
    remaining_calories = max(0.0, float(record["calorie_target"]) - totals["calories"])
    remaining_protein = max(0.0, float(record["protein_g"]) - totals["protein_g"])
    remaining_carbs = max(0.0, float(record["carbs_g"]) - totals["carbs_g"])
    remaining_fat = max(0.0, float(record["fat_g"]) - totals["fat_g"])

    return MealSummary(
        calories=totals["calories"],
        protein_g=totals["protein_g"],
        carbs_g=totals["carbs_g"],
        fat_g=totals["fat_g"],
        remaining_calories=remaining_calories,
        remaining_protein_g=remaining_protein,
        remaining_carbs_g=remaining_carbs,
        remaining_fat_g=remaining_fat,
    )
