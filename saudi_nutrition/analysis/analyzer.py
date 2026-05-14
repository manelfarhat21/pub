"""Analyze and summarize scraped food products with nutrition data."""

from __future__ import annotations

from collections import defaultdict

from saudi_nutrition.models import FoodProduct


class NutritionAnalyzer:
    """Generate summary statistics from a list of enriched FoodProducts."""

    def __init__(self, products: list[FoodProduct]) -> None:
        self.products = products

    def summary(self) -> dict:
        """Return a high-level summary of the dataset."""
        total = len(self.products)
        with_nutrition = sum(
            1 for p in self.products if p.nutrition.calories_kcal is not None
        )
        with_price = sum(
            1 for p in self.products if p.price_sar and p.price_sar != ""
        )

        categories: dict[str, int] = defaultdict(int)
        brands: dict[str, int] = defaultdict(int)
        sources: dict[str, int] = defaultdict(int)
        for p in self.products:
            if p.category:
                categories[p.category] += 1
            if p.brand:
                brands[p.brand] += 1
            if p.source:
                sources[p.source] += 1

        return {
            "total_products": total,
            "products_with_nutrition": with_nutrition,
            "products_with_price": with_price,
            "unique_categories": len(categories),
            "unique_brands": len(brands),
            "sources": dict(sources),
            "top_categories": dict(
                sorted(categories.items(), key=lambda x: x[1], reverse=True)[:10]
            ),
            "top_brands": dict(
                sorted(brands.items(), key=lambda x: x[1], reverse=True)[:10]
            ),
        }

    def price_range(self, category: str | None = None) -> dict:
        """Return min / max / avg price, optionally filtered by category."""
        prices: list[float] = []
        for p in self.products:
            if category and p.category != category:
                continue
            try:
                price = float(p.price_sar)
                if price > 0:
                    prices.append(price)
            except (ValueError, TypeError):
                continue

        if not prices:
            return {"min": None, "max": None, "avg": None, "count": 0}
        return {
            "min": round(min(prices), 2),
            "max": round(max(prices), 2),
            "avg": round(sum(prices) / len(prices), 2),
            "count": len(prices),
        }

    def nutrition_averages(self, category: str | None = None) -> dict:
        """Average macros for products that have nutrition data."""
        sums: dict[str, float] = defaultdict(float)
        count = 0
        for p in self.products:
            if category and p.category != category:
                continue
            n = p.nutrition
            if n.calories_kcal is None:
                continue
            count += 1
            for field_name, value in n.to_dict().items():
                if value is not None:
                    sums[field_name] += value

        if count == 0:
            return {"count": 0}

        averages = {k: round(v / count, 2) for k, v in sums.items()}
        averages["count"] = count
        return averages

    def cheapest_by_calorie(self, top_n: int = 20) -> list[dict]:
        """Products with the lowest SAR-per-100-kcal."""
        scored: list[dict] = []
        for p in self.products:
            try:
                price = float(p.price_sar)
            except (ValueError, TypeError):
                continue
            cal = p.nutrition.calories_kcal
            if not cal or cal <= 0 or price <= 0:
                continue
            scored.append({
                "name": p.name,
                "brand": p.brand,
                "price_sar": price,
                "calories_kcal": cal,
                "sar_per_100kcal": round(price / cal * 100, 2),
                "category": p.category,
                "source": p.source,
            })

        scored.sort(key=lambda x: x["sar_per_100kcal"])
        return scored[:top_n]

    def healthiest_options(self, top_n: int = 20) -> list[dict]:
        """Products with highest protein and lowest sugar (simple score)."""
        scored: list[dict] = []
        for p in self.products:
            n = p.nutrition
            if n.protein_g is None or n.sugars_g is None:
                continue
            score = n.protein_g - n.sugars_g
            scored.append({
                "name": p.name,
                "brand": p.brand,
                "protein_g": n.protein_g,
                "sugars_g": n.sugars_g,
                "fiber_g": n.fiber_g,
                "calories_kcal": n.calories_kcal,
                "health_score": round(score, 2),
                "category": p.category,
                "source": p.source,
            })

        scored.sort(key=lambda x: x["health_score"], reverse=True)
        return scored[:top_n]

    def print_summary(self) -> None:
        """Print a human-readable summary to stdout."""
        s = self.summary()
        print("=" * 60)
        print("  SAUDI NUTRITION PROJECT — DATASET SUMMARY")
        print("=" * 60)
        print(f"  Total products scraped : {s['total_products']}")
        print(f"  With nutrition data    : {s['products_with_nutrition']}")
        print(f"  With price             : {s['products_with_price']}")
        print(f"  Unique categories      : {s['unique_categories']}")
        print(f"  Unique brands          : {s['unique_brands']}")
        print(f"  Sources                : {s['sources']}")
        print()

        pr = self.price_range()
        if pr["count"]:
            print(f"  Price range (SAR)      : {pr['min']} – {pr['max']} (avg {pr['avg']})")
        print()

        na = self.nutrition_averages()
        if na.get("count"):
            print("  Avg nutrition (per 100 g):")
            for k, v in na.items():
                if k != "count":
                    print(f"    {k:25s}: {v}")
        print("=" * 60)
