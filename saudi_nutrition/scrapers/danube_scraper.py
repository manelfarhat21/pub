"""Scraper for https://danube.sa — Danube / HyperPanda online grocery."""

from __future__ import annotations

from saudi_nutrition.config import ScraperConfig
from saudi_nutrition.models import FoodProduct
from saudi_nutrition.scrapers.base_scraper import BaseScraper

DANUBE_API = "https://api.danube.sa/api/v1"


class DanubeScraper(BaseScraper):
    """Fetch products and prices from the Danube online store."""

    source_name = "danube.sa"

    def __init__(self, config: ScraperConfig | None = None) -> None:
        super().__init__(config)
        self.session.headers.update({
            "Referer": "https://www.danube.sa/",
            "Origin": "https://www.danube.sa",
        })

    def get_categories(self) -> list[dict]:
        try:
            data = self._get(f"{DANUBE_API}/categories")
        except Exception as exc:
            print(f"Danube: could not fetch categories — {exc}")
            return self._fallback_categories()

        categories: list[dict] = []
        for item in data if isinstance(data, list) else data.get("data", []):
            cat_id = item.get("id") or item.get("slug", "")
            cat_name = item.get("name") or item.get("title", "")
            categories.append({"id": cat_id, "name": cat_name, "parent_name": None})
            for child in item.get("children", []):
                categories.append({
                    "id": child.get("id") or child.get("slug", ""),
                    "name": child.get("name") or child.get("title", ""),
                    "parent_name": cat_name,
                })
        if not categories:
            return self._fallback_categories()
        return categories

    @staticmethod
    def _fallback_categories() -> list[dict]:
        """Hard-coded top-level categories in case the API is unavailable."""
        return [
            {"id": "fruits-vegetables", "name": "Fruits & Vegetables", "parent_name": None},
            {"id": "meat-poultry", "name": "Meat & Poultry", "parent_name": None},
            {"id": "dairy-eggs", "name": "Dairy & Eggs", "parent_name": None},
            {"id": "bakery", "name": "Bakery", "parent_name": None},
            {"id": "beverages", "name": "Beverages", "parent_name": None},
            {"id": "snacks", "name": "Snacks", "parent_name": None},
            {"id": "canned-goods", "name": "Canned Goods", "parent_name": None},
            {"id": "rice-pasta", "name": "Rice & Pasta", "parent_name": None},
            {"id": "spices-condiments", "name": "Spices & Condiments", "parent_name": None},
            {"id": "frozen-food", "name": "Frozen Food", "parent_name": None},
        ]

    def scrape_products(
        self,
        category_id: int | str | None = None,
        max_pages: int | None = None,
    ) -> list[FoodProduct]:
        categories = self.get_categories()
        if category_id is not None:
            categories = [c for c in categories if str(c["id"]) == str(category_id)]

        all_products: list[FoodProduct] = []
        for idx, cat in enumerate(categories, 1):
            parent = f" ({cat['parent_name']})" if cat.get("parent_name") else ""
            print(f"[{idx}/{len(categories)}] Danube — scraping: {cat['name']}{parent}")
            products = self._scrape_category(cat, max_pages)
            all_products.extend(products)
            print(f"  → {len(products)} products\n")
        return all_products

    def _scrape_category(
        self, category: dict, max_pages: int | None
    ) -> list[FoodProduct]:
        cat_id = category["id"]
        cat_name = category["name"]
        parent_name = category.get("parent_name", "")
        results: list[FoodProduct] = []

        page = 1
        while True:
            if max_pages and page > max_pages:
                break
            try:
                data = self._get(
                    f"{DANUBE_API}/products",
                    params={"category_id": cat_id, "page": page, "per_page": 30},
                )
            except Exception as exc:
                print(f"  Error on page {page} of {cat_name}: {exc}")
                break

            items = (
                data if isinstance(data, list)
                else data.get("data", data.get("products", []))
            )
            if not items:
                break

            print(f"  [{cat_name}] page {page}: {len(items)} products")

            for item in items:
                results.append(FoodProduct(
                    product_id=str(item.get("id", "")),
                    name=item.get("name", item.get("title", "")),
                    name_ar=item.get("name_ar", item.get("title_ar", "")),
                    brand=item.get("brand", {}).get("name", "") if isinstance(item.get("brand"), dict) else str(item.get("brand", "")),
                    category=cat_name,
                    parent_category=parent_name or "",
                    price_sar=str(item.get("price", item.get("sell_price", ""))),
                    original_price_sar=str(item.get("original_price", item.get("price", ""))),
                    discount_label=item.get("discount_label", ""),
                    size=str(item.get("size", item.get("weight", ""))),
                    unit=item.get("unit", item.get("uom", "")),
                    barcode=item.get("barcode", ""),
                    sku=item.get("sku", ""),
                    availability="In Stock" if item.get("in_stock", True) else "Out of Stock",
                    image_url=item.get("image", item.get("image_url", "")),
                    description=item.get("description", ""),
                    source=self.source_name,
                ))

            has_next = data.get("next_page_url") or data.get("has_more", False)
            if not has_next:
                break
            page += 1

        return results
