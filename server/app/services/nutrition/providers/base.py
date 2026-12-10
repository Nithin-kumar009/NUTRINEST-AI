"""Base class for nutrition data providers."""

from abc import ABC, abstractmethod
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class FoodSource(str, Enum):
    USDA = "usda"
    EDAMAM = "edamam"
    INDIAN_DATASET = "indian_dataset"
    USER_GENERATED = "user_generated"


class Nutrient(BaseModel):
    """Standardized nutrient representation."""
    name: str
    amount: float
    unit: str
    source: Optional[FoodSource] = None
    provider_id: Optional[str] = None
    is_estimated: bool = False


class FoodItem(BaseModel):
    """Standardized food item representation."""
    id: str
    name: str
    description: Optional[str] = None
    brand: Optional[str] = None
    is_common_food: bool = True
    nutrients: List[Nutrient] = Field(default_factory=list)
    calories: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None
    fiber_g: Optional[float] = None
    sugar_g: Optional[float] = None
    source: FoodSource
    provider_id: Optional[str] = None
    data_retrieved_date: Optional[datetime] = None
    license_info: Optional[str] = None
    measurements_available: dict = Field(default_factory=dict)


class NutritionProviderError(Exception):
    """Base exception for nutrition provider errors."""
    pass


class RateLimitError(NutritionProviderError):
    """Raised when rate limit is exceeded."""
    pass


class AuthenticationError(NutritionProviderError):
    """Raised when API authentication fails."""
    pass


class DataNotFoundError(NutritionProviderError):
    """Raised when food item is not found."""
    pass


class BaseNutritionProvider(ABC):
    """Abstract base class for nutrition data providers."""

    def __init__(self, api_key: str, rate_limit: int = 100, rate_limit_window: int = 60):
        self.api_key = api_key
        self.rate_limit = rate_limit
        self.rate_limit_window = rate_limit_window
        self._source = FoodSource.USER_GENERATED
        self._license_info = None

    @property
    def source(self) -> FoodSource:
        return self._source

    @property
    def license_info(self) -> str | None:
        return self._license_info

    @abstractmethod
    async def search_food(self, query: str, max_results: int = 10) -> list[FoodItem]:
        """Search for food items matching the query."""
        pass

    @abstractmethod
    async def get_food_details(self, food_id: str) -> FoodItem:
        """Get detailed nutritional information for a specific food."""
        pass

    @abstractmethod
    async def get_nutrient_info(self, nutrient_id: str) -> dict:
        """Get information about a specific nutrient."""
        pass

    def normalize_units(self, amount: float, unit: str) -> tuple[float, str]:
        """Normalize units to standard format."""
        unit_lower = unit.lower().strip()

        # Weight conversions to grams
        weight_units = {
            "g": "g", "gram": "g", "grams": "g",
            "kg": "kg", "kilogram": "kg", "kilograms": "kg",
            "mg": "mg", "milligram": "mg", "milligrams": "mg",
            "ug": "ug", "mcg": "ug", "microgram": "ug", "micrograms": "ug",
            "oz": "oz", "ounce": "oz", "ounces": "oz",
            "lb": "lb", "pound": "lb", "pounds": "lb",
            "mg": "mg",
        }

        # Volume conversions to ml
        volume_units = {
            "ml": "ml", "milliliter": "ml", "milliliters": "ml",
            "l": "l", "liter": "l", "liters": "l",
            "tsp": "tsp", "teaspoon": "tsp", "teaspoons": "tsp",
            "tbsp": "tbsp", "tablespoon": "tbsp", "tablespoons": "tbsp",
            "cup": "cup", "cups": "cup",
            "fl oz": "fl_oz", "fluid ounce": "fl_oz", "fluid ounces": "fl_oz",
        }

        if unit_lower in weight_units:
            return amount, weight_units[unit_lower]
        elif unit_lower in volume_units:
            return amount, volume_units[unit_lower]

        return amount, unit

    def calculate_per_100g(self, amount: float, unit: str) -> float:
        """Convert amount to per 100g value."""
        # Simplified - actual implementation would need density data
        return amount