"""Nutrition data providers — enrich scraped products with nutritional facts."""

from saudi_nutrition.nutrition.openfoodfacts import OpenFoodFactsProvider
from saudi_nutrition.nutrition.usda import USDAProvider

__all__ = ["OpenFoodFactsProvider", "USDAProvider"]
