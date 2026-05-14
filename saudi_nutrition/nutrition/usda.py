"""Enrich products with nutrition data from USDA FoodData Central."""

from __future__ import annotations

import time

import requests

from saudi_nutrition.config import APIConfig
from saudi_nutrition.models import FoodProduct, NutritionFacts

NUTRIENT_MAP = {
    1008: "calories_kcal",
    1003: "protein_g",
    1004: "fat_g",
    1258: "saturated_fat_g",
    1005: "carbohydrates_g",
    2000: "sugars_g",
    1079: "fiber_g",
    1093: "sodium_mg",
    1253: "cholesterol_mg",
    1092: "potassium_mg",
    1087: "calcium_mg",
    1089: "iron_mg",
    1104: "vitamin_a_iu",
    1162: "vitamin_c_mg",
}


class USDAProvider:
    """Look up nutrition data via the USDA FoodData Central API.

    The free DEMO_KEY allows ~30 requests/hour.  Set the env var
    USDA_API_KEY for higher limits.
    """

    def __init__(self, config: APIConfig | None = None) -> None:
        self.config = config or APIConfig()
        self.base = self.config.usda_base_url
        self.api_key = self.config.usda_api_key

    def enrich_product(self, product: FoodProduct) -> FoodProduct:
        facts = self._search(product.name)
        if facts:
            product.nutrition = facts
        return product

    def enrich_products(self, products: list[FoodProduct]) -> list[FoodProduct]:
        total = len(products)
        enriched = 0
        for idx, product in enumerate(products, 1):
            if product.nutrition.calories_kcal is not None:
                enriched += 1
                continue
            self.enrich_product(product)
            if product.nutrition.calories_kcal is not None:
                enriched += 1
            if idx % 20 == 0 or idx == total:
                print(f"  USDA enrichment: {idx}/{total} ({enriched} matched)")
            time.sleep(1.2)
        print(f"  USDA enrichment complete: {enriched}/{total} products matched\n")
        return products

    def _search(self, query: str) -> NutritionFacts | None:
        if not query:
            return None
        url = f"{self.base}/foods/search"
        params = {
            "api_key": self.api_key,
            "query": query,
            "pageSize": 1,
            "dataType": "Survey (FNDDS),SR Legacy",
        }
        try:
            resp = requests.get(url, params=params, timeout=20)
            resp.raise_for_status()
            data = resp.json()
        except Exception:
            return None

        foods = data.get("foods", [])
        if not foods:
            return None

        return self._extract_nutrients(foods[0])

    @staticmethod
    def _extract_nutrients(food: dict) -> NutritionFacts | None:
        nutrients = food.get("foodNutrients", [])
        if not nutrients:
            return None

        values: dict[str, float | None] = {}
        for n in nutrients:
            nid = n.get("nutrientId")
            if nid in NUTRIENT_MAP:
                try:
                    values[NUTRIENT_MAP[nid]] = round(float(n.get("value", 0)), 2)
                except (ValueError, TypeError):
                    values[NUTRIENT_MAP[nid]] = None

        if not values:
            return None
        return NutritionFacts(**values)
