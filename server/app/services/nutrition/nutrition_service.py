"""Main nutrition service that orchestrates provider calls."""

from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime
from app.services.nutrition.providers import (
    USDAProvider,
    EdamamProvider,
    IndianFoodProvider,
    FoodItem,
    NutritionProviderError,
)
from app.core.config import get_settings


class NutritionSearchResult(BaseModel):
    """Result from searching across providers."""
    food_name: str
    provider: str
    food: FoodItem
    confidence: float = Field(ge=0, le=1)


class NutritionService:
    """
    Service for retrieving and normalizing nutrition data from multiple providers.

    Provider Priority:
    1. USDA FoodData Central (primary, free)
    2. Edamam (optional, requires credentials)
    3. Indian food datasets (requires licensing)
    """

    def __init__(self):
        settings = get_settings()

        # Initialize providers
        self.usda: Optional[USDAProvider] = None
        self.edamam: Optional[EdamamProvider] = None
        self.indian: Optional[IndianFoodProvider] = None

        # Initialize USDA (primary provider)
        if settings.USDA_API_KEY:
            self.usda = USDAProvider(settings.USDA_API_KEY)

        # Initialize Edamam (optional provider)
        if settings.EDAMAM_APP_ID and settings.EDAMAM_APP_KEY:
            self.edamam = EdamamProvider(settings.EDAMAM_APP_ID, settings.EDAMAM_APP_KEY)

        # Initialize Indian food (requires licensing)
        # Note: Indian dataset should be loaded separately with proper license verification
        self._indian_loaded = False

    async def search_food(self, query: str, max_results: int = 10) -> list[NutritionSearchResult]:
        """
        Search for food items across all configured providers.
        Results are merged and deduplicated.
        """
        results = []
        seen_names = set()

        # Search USDA first (primary provider)
        if self.usda:
            try:
                usda_results = await self.usda.search_food(query, max_results * 2)
                for food in usda_results:
                    food_lower = food.name.lower()
                    if food_lower not in seen_names:
                        seen_names.add(food_lower)
                        results.append(NutritionSearchResult(
                            food_name=food.name,
                            provider="usda",
                            food=food,
                            confidence=0.95 if food.calories else 0.85,
                        ))
            except NutritionProviderError:
                pass  # Continue to other providers

        # Search Edamam if available
        if self.edamam and len(results) < max_results:
            try:
                edamam_results = await self.edamam.search_food(query, max_results)
                for food in edamam_results:
                    food_lower = food.name.lower()
                    if food_lower not in seen_names:
                        seen_names.add(food_lower)
                        results.append(NutritionSearchResult(
                            food_name=food.name,
                            provider="edamam",
                            food=food,
                            confidence=0.90 if food.calories else 0.80,
                        ))
            except NutritionProviderError:
                pass

        return results[:max_results]

    async def get_food_nutrition(self, food_id: str) -> Optional[FoodItem]:
        """
        Get detailed nutrition information for a specific food.

        Args:
            food_id: Food identifier with provider prefix (e.g., "usda_12345", "edamam_abc")

        Returns:
            FoodItem with complete nutrition data, or None if not found
        """
        if food_id.startswith("usda_") and self.usda:
            try:
                return await self.usda.get_food_details(food_id.replace("usda_", "", 1))
            except NutritionProviderError:
                return None

        if food_id.startswith("edamam_") and self.edamam:
            try:
                return await self.edamam.get_food_details(food_id.replace("edamam_", "", 1))
            except NutritionProviderError:
                return None

        if food_id.startswith("indian_"):
            if not self._indian_loaded and self.indian:
                # Load Indian dataset if not already loaded
                pass
            if self.indian and self._indian_loaded:
                try:
                    return await self.indian.get_food_details(food_id.replace("indian_", "", 1))
                except NutritionProviderError:
                    return None

        return None

    def get_provider_status(self) -> dict:
        """Get status of all providers."""
        return {
            "usda": {
                "configured": self.usda is not None,
                "license": "Public domain",
                "rate_limit_issues": False,
            },
            "edamam": {
                "configured": self.edamam is not None,
                "license": "Requires subscription",
                "rate_limit_issues": False,
            },
            "indian_dataset": {
                "configured": self._indian_loaded,
                "license": "Requires permission",
                "requires_licensing": True,
            },
        }

    def calculate_nutrition_per_serving(
        self,
        food: FoodItem,
        serving_grams: float,
        per_100g: bool = False,
    ) -> dict:
        """
        Calculate nutrition values for a given serving size.

        Args:
            food: Food item with nutrient data (assumed to be per 100g if from USDA/standard sources)
            serving_grams: Target serving size in grams
            per_100g: Return values per 100g instead of per serving

        Returns:
            Dictionary with calculated nutrition values
        """
        if per_100g:
            return {
                "calories_per_100g": food.calories,
                "protein_g_per_100g": food.protein_g,
                "carbs_g_per_100g": food.carbs_g,
                "fat_g_per_100g": food.fat_g,
            }

        if serving_grams <= 0:
            return {"message": "Invalid serving size"}

        if not food.calories and not food.nutrients:
            return {"message": "Nutrition data not available for this food"}

        # Scaling factor: per-100g values * (serving_grams / 100)
        scale = serving_grams / 100.0

        # Scale main nutrients
        scaled_calories = round(food.calories * scale, 2) if food.calories is not None else None
        scaled_protein = round(food.protein_g * scale, 2) if food.protein_g is not None else None
        scaled_carbs = round(food.carbs_g * scale, 2) if food.carbs_g is not None else None
        scaled_fat = round(food.fat_g * scale, 2) if food.fat_g is not None else None

        # Scale detailed nutrients if available
        scaled_nutrients = []
        for nutrient in food.nutrients:
            if nutrient.amount is not None:
                scaled_amount = round(nutrient.amount * scale, 4)
                scaled_nutrients.append({
                    "name": nutrient.name,
                    "amount": scaled_amount,
                    "unit": nutrient.unit,
                    "source": nutrient.source.value if nutrient.source else None,
                    "provider_id": nutrient.provider_id,
                    "is_estimated": nutrient.is_estimated,
                })
            else:
                scaled_nutrients.append({
                    "name": nutrient.name,
                    "amount": None,
                    "unit": nutrient.unit,
                    "source": nutrient.source.value if nutrient.source else None,
                    "provider_id": nutrient.provider_id,
                    "is_estimated": nutrient.is_estimated,
                })

        return {
            "serving_size_grams": serving_grams,
            "calories": scaled_calories,
            "protein_g": scaled_protein,
            "carbs_g": scaled_carbs,
            "fat_g": scaled_fat,
            "nutrients": scaled_nutrients,
            "data_source": food.source.value,
            "per_100g_values": {
                "calories_per_100g": food.calories,
                "protein_g_per_100g": food.protein_g,
                "carbs_g_per_100g": food.carbs_g,
                "fat_g_per_100g": food.fat_g,
            },
        }

    def trace_data_source(self, food: FoodItem) -> dict:
        """
        Return source metadata for traceability requirements.
        """
        return {
            "provider": food.source.value,
            "provider_id": food.provider_id,
            "retrieval_date": food.data_retrieved_date.isoformat() if food.data_retrieved_date else None,
            "license_info": food.license_info,
        }