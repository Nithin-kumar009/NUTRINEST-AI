"""Tests for nutrition service."""

import pytest
from app.services.nutrition import NutritionService
from app.services.nutrition.providers import FoodItem, Nutrient, FoodSource


class MockNutrient:
    def __init__(self, name: str, amount: float, unit: str):
        self.name = name
        self.amount = amount
        self.unit = unit
        self.source = None
        self.provider_id = None
        self.is_estimated = False


class MockFoodItem:
    def __init__(self):
        self.calories = 355  # per 100g
        self.protein_g = 7.5
        self.carbs_g = 77.0
        self.fat_g = 3.4
        self.nutrients = [
            type('Nutrient', (), {'name': 'Energy', 'amount': 355, 'unit': 'kcal', 'source': None, 'provider_id': None, 'is_estimated': False})(),
            type('Nutrient', (), {'name': 'Protein', 'amount': 7.5, 'unit': 'g', 'source': None, 'provider_id': None, 'is_estimated': False})(),
            type('Nutrient', (), {'name': 'Carbohydrate', 'amount': 77.0, 'unit': 'g', 'source': None, 'provider_id': None, 'is_estimated': False})(),
            type('Nutrient', (), {'name': 'Fat', 'amount': 3.4, 'unit': 'g', 'source': None, 'provider_id': None, 'is_estimated': False})(),
        ]
        class Source:
            value = 'usda'
        self.source = Source()


def test_calculate_nutrition_per_serving_150g():
    """Test calculation for 150g serving from per-100g data."""
    ns = NutritionService()
    food = MockFoodItem()

    result = ns.calculate_nutrition_per_serving(food, 150)

    assert result["calories"] == 532.5  # 355 * 1.5
    assert result["protein_g"] == 11.25  # 7.5 * 1.5
    assert result["carbs_g"] == 115.5  # 77.0 * 1.5
    assert result["fat_g"] == 5.1  # 3.4 * 1.5
    assert result["serving_size_grams"] == 150


def test_calculate_nutrition_per_serving_50g():
    """Test calculation for 50g serving from per-100g data."""
    ns = NutritionService()
    food = MockFoodItem()

    result = ns.calculate_nutrition_per_serving(food, 50)

    assert result["calories"] == 177.5  # 355 * 0.5
    assert result["protein_g"] == 3.75  # 7.5 * 0.5
    assert result["carbs_g"] == 38.5  # 77.0 * 0.5
    assert result["fat_g"] == 1.7  # 3.4 * 0.5


def test_calculate_nutrition_per_serving_100g():
    """Test calculation for 100g serving (should match per-100g values)."""
    ns = NutritionService()
    food = MockFoodItem()

    result = ns.calculate_nutrition_per_serving(food, 100)

    assert result["calories"] == 355
    assert result["protein_g"] == 7.5
    assert result["carbs_g"] == 77.0
    assert result["fat_g"] == 3.4


def test_calculate_nutrition_per_serving_per_100g_flag():
    """Test per_100g flag returns per-100g values."""
    ns = NutritionService()
    food = MockFoodItem()

    result = ns.calculate_nutrition_per_serving(food, 150, per_100g=True)

    assert result["calories_per_100g"] == 355
    assert result["protein_g_per_100g"] == 7.5
    assert result["carbs_g_per_100g"] == 77.0
    assert result["fat_g_per_100g"] == 3.4


def test_calculate_nutrition_per_serving_invalid_serving():
    """Test invalid serving size returns error message."""
    ns = NutritionService()
    food = MockFoodItem()

    result = ns.calculate_nutrition_per_serving(food, 0)
    assert "message" in result
    assert "Invalid serving size" in result["message"]

    result = ns.calculate_nutrition_per_serving(food, -10)
    assert "message" in result
    assert "Invalid serving size" in result["message"]


def test_calculate_nutrition_per_serving_missing_data():
    """Test handling of missing nutrition data."""
    ns = NutritionService()

    class EmptyFood:
        calories = None
        protein_g = None
        carbs_g = None
        fat_g = None
        nutrients = []
        class Source:
            value = 'usda'
        source = Source()

    food = EmptyFood()
    result = ns.calculate_nutrition_per_serving(food, 100)
    assert "message" in result
    assert "Nutrition data not available" in result["message"]


def test_calculate_nutrition_preserves_units():
    """Test that units are preserved in scaled nutrients."""
    ns = NutritionService()
    food = MockFoodItem()

    result = ns.calculate_nutrition_per_serving(food, 150)

    for nutrient in result["nutrients"]:
        assert "unit" in nutrient
        assert nutrient["unit"] in ["kcal", "g"]


def test_calculate_nutrition_preserves_missing_nutrients():
    """Test that missing nutrients (None) are preserved as None."""
    ns = NutritionService()

    class FoodWithMissing:
        calories = 355
        protein_g = 7.5
        carbs_g = 77.0
        fat_g = 3.4
        nutrients = [
            type('Nutrient', (), {'name': 'Energy', 'amount': 355, 'unit': 'kcal', 'source': None, 'provider_id': None, 'is_estimated': False})(),
            type('Nutrient', (), {'name': 'Vitamin C', 'amount': None, 'unit': 'mg', 'source': None, 'provider_id': None, 'is_estimated': False})(),
        ]
        class Source:
            value = 'usda'
        source = Source()

    food = FoodWithMissing()
    result = ns.calculate_nutrition_per_serving(food, 150)

    vit_c = next(n for n in result["nutrients"] if n["name"] == "Vitamin C")
    assert vit_c["amount"] is None
    assert vit_c["unit"] == "mg"