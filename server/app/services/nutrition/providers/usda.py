"""USDA FoodData Central API provider implementation."""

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

USDA_API_BASE = "https://api.nal.usda.gov/fdc/v1"


class FdcFoodResponse(BaseModel):
    """Response model for FDC food endpoint."""
    fdcId: int
    description: str
    dataType: str
    foodNutrients: List[dict] = Field(default_factory=list)
    foods: Optional[List[dict]] = None


class USDAProvider(BaseNutritionProvider):
    """USDA FoodData Central API provider."""

    def __init__(self, api_key: str):
        super().__init__(api_key)
        self._source = FoodSource.USDA
        self._license_info = "Public domain data from USDA FoodData Central"

    async def search_food(self, query: str, max_results: int = 10) -> list[FoodItem]:
        """Search for food items in USDA FoodData Central."""
        if not self.api_key:
            raise NutritionProviderError("USDA API key not configured")

        params = {"api_key": self.api_key, "pageSize": max_results}
        headers = {"Content-Type": "application/json"}

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{USDA_API_BASE}/foods/search",
                    params=params,
                    headers=headers,
                    timeout=30.0,
                )
                response.raise_for_status()
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    raise NutritionProviderError("USDA API rate limit exceeded")
                raise NutritionProviderError(f"USDA API error: {e}")

        data = response.json()

        if not data.get("foods"):
            return []

        results = []
        for food_data in data.get("foods", []):
            food_item = self._parse_food_item(food_data)
            if food_item:
                results.append(food_item)

        return results

    async def get_food_details(self, food_id: str) -> FoodItem:
        """Get detailed nutritional information for a USDA food item."""
        if not self.api_key:
            raise NutritionProviderError("USDA API key not configured")

        headers = {"Content-Type": "application/json"}

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{USDA_API_BASE}/food/{food_id}",
                    params={"api_key": self.api_key},
                    headers=headers,
                    timeout=30.0,
                )
                response.raise_for_status()
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 404:
                    raise DataNotFoundError(f"Food ID {food_id} not found in USDA database")
                raise NutritionProviderError(f"USDA API error: {e}")

        food_data = response.json()
        return self._parse_food_item(food_data)

    async def get_nutrient_info(self, nutrient_id: int) -> dict:
        """Get information about a specific nutrient by ID."""
        if not self.api_key:
            raise NutritionProviderError("USDA API key not configured")

        headers = {"Content-Type": "application/json"}

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{USDA_API_BASE}/nutrient/{nutrient_id}",
                params={"api_key": self.api_key},
                headers=headers,
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    def _parse_food_item(self, food_data: dict) -> Optional[FoodItem]:
        """Parse USDA food data into standardized format."""
        fdc_id = food_data.get("fdcId")
        description = food_data.get("description", "")

        if not fdc_id:
            return None

        nutrients = []
        calorie_value = None
        protein_value = None
        carb_value = None
        fat_value = None

        # Parse nutrients
        food_nutrients = food_data.get("foodNutrients", [])
        for nutrient in food_nutrients:
            name = nutrient.get("nutrientName", "")
            amount = nutrient.get("amount")
            unit = nutrient.get("unitName", "")
            number = nutrient.get("nutrient.number", "")

            if amount is not None and name:
                nutrient_item = Nutrient(
                    name=name,
                    amount=amount,
                    unit=unit,
                    source=self.source,
                    provider_id=f"usda_nut_{number}",
                )
                nutrients.append(nutrient_item)

                # Track common nutrients
                if "energy" in name.lower() or "calories" in name.lower():
                    calorie_value = amount
                elif "protein" in name.lower():
                    protein_value = amount
                elif "carbohydrate" in name.lower():
                    carb_value = amount
                elif "fat" in name.lower() and "saturated" not in name.lower():
                    fat_value = amount

        return FoodItem(
            id=f"usda_{fdc_id}",
            name=description,
            description=food_data.get("dataType", ""),
            brand=food_data.get("brandOwner"),
            is_common_food=food_data.get("dataType") == "Foundation",
            nutrients=nutrients,
            calories=calorie_value,
            protein_g=protein_value,
            carbs_g=carb_value,
            fat_g=fat_value,
            source=self.source,
            provider_id=str(fdc_id),
            data_retrieved_date=datetime.utcnow(),
            license_info=self.license_info,
        )