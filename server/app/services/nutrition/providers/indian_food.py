"""Indian food composition data provider implementation.

This module provides access to Indian food composition data.
IMPORTANT: This is an import-ready architecture. Actual Indian food data
must be imported with proper licensing and permissions.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from .base import (
    BaseNutritionProvider,
    FoodItem,
    Nutrient,
    FoodSource,
    NutritionProviderError,
)

# Import-ready data structure for Indian food composition datasets
# These would be populated from licensed ICMR-NIN IFCT data or other approved sources
_INDIAN_FOOD_CATALOG: dict[str, dict] = {}


class IndianFoodProvider(BaseNutritionProvider):
    """
    Provider for Indian food composition data.

    IMPORTANT: Indian food data requires proper licensing.
    This provider is designed to import properly licensed datasets.
    Never scrape or redistribute ICMR-NIN IFCT data without permission.
    """

    def __init__(self, data_directory: Optional[str] = None):
        super().__init__(api_key="")  # No API key for local dataset
        self._source = FoodSource.INDIAN_DATASET
        self._license_info = "Requires proper licensing - see docs/nutrition-data-sources.md"
        self.data_directory = data_directory
        self._is_configured = False
        self._license_verified = False

    @property
    def is_configured(self) -> bool:
        """Check if licensed data is loaded."""
        return self._is_configured and self._license_verified

    def load_dataset(self, license_verified: bool = False) -> bool:
        """
        Load Indian food dataset from configured directory or embedded data.

        IMPORTANT: This method should only load data that has been
        properly licensed for use.

        Args:
            license_verified: Must be True if using non-open-source data

        Returns:
            True if data loaded successfully
        """
        if not license_verified and _INDIAN_FOOD_CATALOG:
            # Data exists but no license verification provided
            raise NutritionProviderError(
                "License verification required for Indian food data. "
                "See docs/nutrition-data-sources.md for licensing requirements."
            )

        # In production, this would load from licensed data files
        # For now, initialize with empty catalog requiring proper data import
        self._is_configured = True
        self._license_verified = license_verified

        # Populate with sample structure - in production, load actual licensed data
        if license_verified:
            self._populate_from_licensed_source()

        return True

    def _populate_from_licensed_source(self):
        """Populate catalog from licensed Indian food dataset."""
        global _INDIAN_FOOD_CATALOG
        # This would be implemented when licensed data is available
        # For now, catalog remains empty to prevent using unlicensed data
        pass

    async def search_food(self, query: str, max_results: int = 10) -> list[FoodItem]:
        """Search for Indian foods in the loaded catalog."""
        if not self.is_configured:
            raise NutritionProviderError(
                "Indian food provider not properly configured. "
                "Load licensed dataset first."
            )

        results = []
        query_lower = query.lower()

        for food_id, food_data in _INDIAN_FOOD_CATALOG.items():
            if query_lower in food_data.get("name", "").lower():
                food_item = FoodItem(
                    id=food_id,
                    name=food_data.get("name", ""),
                    description=food_data.get("category", ""),
                    nutrients=[
                        Nutrient(
                            name=n["name"],
                            amount=n["amount"],
                            unit=n["unit"],
                            source=self.source,
                        )
                        for n in food_data.get("nutrients", [])
                    ],
                    calories=food_data.get("calories"),
                    protein_g=food_data.get("protein_g"),
                    carbs_g=food_data.get("carbs_g"),
                    fat_g=food_data.get("fat_g"),
                    source=self.source,
                    license_info=self._license_info,
                    data_retrieved_date=datetime.utcnow(),
                )
                results.append(food_item)

            if len(results) >= max_results:
                break

        return results

    async def get_food_details(self, food_id: str) -> FoodItem:
        """Get detailed nutritional information for an Indian food item."""
        if not self.is_configured:
            raise NutritionProviderError(
                "Indian food provider not properly configured."
            )

        if food_id not in _INDIAN_FOOD_CATALOG:
            raise NutritionProviderError(f"Indian food '{food_id}' not found in licensed dataset")

        food_data = _INDIAN_FOOD_CATALOG[food_id]

        return FoodItem(
            id=food_id,
            name=food_data.get("name", ""),
            description=food_data.get("category", ""),
            nutrients=[
                Nutrient(
                    name=n["name"],
                    amount=n["amount"],
                    unit=n["unit"],
                    source=self.source,
                )
                for n in food_data.get("nutrients", [])
            ],
            calories=food_data.get("calories"),
            protein_g=food_data.get("protein_g"),
            carbs_g=food_data.get("carbs_g"),
            fat_g=food_data.get("fat_g"),
            source=self.source,
            license_info=self._license_info,
            data_retrieved_date=datetime.utcnow(),
        )

    async def get_nutrient_info(self, nutrient_id: str) -> dict:
        """Not applicable for Indian food local dataset."""
        return {"note": "Nutrient info not available via Indian food provider"}

    def get_common_indian_foods(self) -> list[str]:
        """
        Get list of common Indian food categories.

        These are the food categories that should be available
        in a properly licensed Indian food composition dataset.
        """
        return [
            "Rice varieties",
            "Millets (Jowar, Bajra, Ragi, Maize)",
            "Wheat and wheat products",
            "Pulses and legumes",
            "Vegetables",
            "Fruits",
            "Dairy products",
            "Nuts and seeds",
            "Spices and seasonings",
            "Traditional Indian dishes",
            "Oil and ghee",
            "Sugar and sweeteners",
        ]