"""Enrich products with nutrition data from OpenFoodFacts (free, no key needed)."""

from __future__ import annotations

import time

import requests

from saudi_nutrition.config import APIConfig
from saudi_nutrition.models import FoodProduct, NutritionFacts


class OpenFoodFactsProvider:
    """Look up nutrition data by barcode or product name via OpenFoodFacts."""

    def __init__(self, config: APIConfig | None = None) -> None:
        self.config = config or APIConfig()
        self.base = self.config.openfoodfacts_base_url
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "SaudiNutritionProject/1.0 (https://github.com/manelfarhat21/pub)",
        })

    def enrich_product(self, product: FoodProduct) -> FoodProduct:
        """Try barcode lookup first, then fall back to search."""
        if product.barcode:
            facts = self._lookup_barcode(product.barcode)
            if facts:
                product.nutrition = facts
                return product

        facts = self._search_product(product.name)
        if facts:
            product.nutrition = facts
        return product

    def enrich_products(self, products: list[FoodProduct]) -> list[FoodProduct]:
        total = len(products)
        enriched = 0
        for idx, product in enumerate(products, 1):
            self.enrich_product(product)
            if product.nutrition.calories_kcal is not None:
                enriched += 1
            if idx % 50 == 0 or idx == total:
                print(f"  Nutrition enrichment: {idx}/{total} ({enriched} matched)")
            time.sleep(0.2)
        print(f"  Enrichment complete: {enriched}/{total} products matched\n")
        return products

    def _lookup_barcode(self, barcode: str) -> NutritionFacts | None:
        url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
        try:
            resp = self.session.get(url, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception:
            return None

        if data.get("status") != 1:
            return None
        return self._extract_nutrients(data.get("product", {}))

    def _search_product(self, name: str) -> NutritionFacts | None:
        if not name:
            return None
        url = f"{self.base}/search"
        params = {
            "search_terms": name,
            "search_simple": 1,
            "json": 1,
            "page_size": 1,
            "fields": "nutriments",
        }
        try:
            resp = self.session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception:
            return None

        products = data.get("products", [])
        if not products:
            return None
        return self._extract_nutrients(products[0])

    @staticmethod
    def _extract_nutrients(product: dict) -> NutritionFacts | None:
        n = product.get("nutriments", {})
        if not n:
            return None

        def _v(key: str) -> float | None:
            val = n.get(f"{key}_100g") or n.get(key)
            if val is None:
                return None
            try:
                return round(float(val), 2)
            except (ValueError, TypeError):
                return None

        facts = NutritionFacts(
            calories_kcal=_v("energy-kcal"),
            protein_g=_v("proteins"),
            fat_g=_v("fat"),
            saturated_fat_g=_v("saturated-fat"),
            carbohydrates_g=_v("carbohydrates"),
            sugars_g=_v("sugars"),
            fiber_g=_v("fiber"),
            sodium_mg=_v("sodium") and round((_v("sodium") or 0) * 1000, 2),
            cholesterol_mg=_v("cholesterol"),
            potassium_mg=_v("potassium"),
            calcium_mg=_v("calcium"),
            iron_mg=_v("iron"),
            vitamin_a_iu=_v("vitamin-a"),
            vitamin_c_mg=_v("vitamin-c"),
        )
        if facts.calories_kcal is None and facts.protein_g is None:
            return None
        return facts
