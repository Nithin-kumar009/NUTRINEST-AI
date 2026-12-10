"""Edamam Food Database API provider implementation."""

import httpx
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from .base import (
    BaseNutritionProvider,
    FoodItem,
    Nutrient,
    FoodSource,
    DataNotFoundError,
    NutritionProviderError,
)

EDAMAM_API_BASE = "https://api.edamam.com"


class EdamamFoodResponse(BaseModel):
    """Response model for Edamam food endpoint."""
    text: str
    hint: Optional[str] = None
    calories: Optional[float] = None
    totalFat: Optional[float] = None
    saturatedFat: Optional[float] = None
    cholosterol: Optional[float] = None
    sodium: Optional[float] = None
    totalCarbohydrates: Optional[float] = None
    sugar: Optional[float] = None
    fiber: Optional[float] = None
    protein: Optional[float] = None
    recipeIngredientTexts: List[str] = Field(default_factory=list)


class EdamamProvider(BaseNutritionProvider):
    """Edamam Food Database API provider."""

    def __init__(self, app_id: str, app_key: str):
        super().__init__(app_key)  # app_key as api_key
        self.app_id = app_id
        self.app_key = app_key
        self._source = FoodSource.EDAMAM
        self._license_info = "Edamam Food Database API - Requires valid subscription"

    async def search_food(self, query: str, max_results: int = 10) -> list[FoodItem]:
        """Search for food items in Edamam Food Database."""
        if not self.app_id or not self.app_key:
            raise NutritionProviderError("Edamam app_id and app_key required")

        params = {"q": query, "app_id": self.app_id, "app_key": self.app_key}

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{EDAMAM_API_BASE}/api/food-database/v2/search",
                    params=params,
                    timeout=30.0,
                )
                response.raise_for_status()
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    raise NutritionProviderError("Edamam API rate limit exceeded")
                raise NutritionProviderError(f"Edamam API error: {e}")

        data = response.json()

        if not data.get("hints"):
            return []

        results = []
        for hint_data in data.get("hints", [])[:max_results]:
            food_data = hint_data.get("food", {})
            if food_data:
                food_item = self._parse_food_item(food_data)
                if food_item:
                    results.append(food_item)

        return results

    async def get_food_details(self, food_id: str) -> FoodItem:
        """Get detailed nutritional information for an Edamam food item."""
        if not self.app_id or not self.app_key:
            raise NutritionProviderError("Edamam app_id and app_key required")

        params = {"ingr": food_id, "app_id": self.app_id, "app_key": self.app_key}

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{EDAMAM_API_BASE}/api/food-database/v2/parser",
                params=params,
                timeout=30.0,
            )
            response.raise_for_status()

        data = response.json()

        if not data.get("text"):
            raise DataNotFoundError(f"Food '{food_id}' not found in Edamam database")

        return self._parse_parser_response(data)

    async def get_nutrient_info(self, nutrient_id: str) -> dict:
        """Edamam doesn't provide nutrient info by ID directly."""
        return {"note": "Nutrient info not available via Edamam API"}

    def _parse_food_item(self, food_data: dict) -> Optional[FoodItem]:
        """Parse Edamam food data into standardized format."""
        food_id = food_data.get("foodId")
        name = food_data.get("label", "")
        category = food_data.get("category", "")

        if not food_id or not name:
            return None

        nutrients = []
        nutrition_list = food_data.get("nutrients", [])

        for nutrient in nutrition_list:
            nutrient_item = Nutrient(
                name=nutrient.get("title", ""),
                amount=nutrient.get("amount", 0),
                unit=nutrient.get("unit", ""),
                source=self.source,
                provider_id=nutrient.get("nutrientId"),
            )
            nutrients.append(nutrient_item)

        return FoodItem(
            id=f"edamam_{food_id}",
            name=name,
            description=category,
            is_common_food=True,
            nutrients=nutrients,
            calories=food_data.get("calories"),
            protein_g=None,
            carbs_g=None,
            fat_g=None,
            source=self.source,
            provider_id=food_id,
            data_retrieved_date=datetime.utcnow(),
            license_info=self.license_info,
        )

    def _parse_parser_response(self, data: dict) -> FoodItem:
        """Parse parser response into FoodItem."""
        nutrients = []
        nutrients_list = data.get("nutrients", [])

        for n in nutrients_list:
            nutrient_item = Nutrient(
                name=n.get("title", ""),
                amount=n.get("amount", 0),
                unit=n.get("unit", ""),
                source=self.source,
            )
            nutrients.append(nutrient_item)

        return FoodItem(
            id=f"edamam_{data.get('foodId')}",
            name=data.get("text", ""),
            nutrients=nutrients,
            calories=data.get("calories"),
            source=self.source,
            provider_id=data.get("foodId"),
            data_retrieved_date=datetime.utcnow(),
            license_info=self.license_info,
        )