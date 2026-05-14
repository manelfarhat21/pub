"""Scraper for https://panda.sa — one of Saudi Arabia's largest grocery chains."""

from __future__ import annotations

from saudi_nutrition.config import ScraperConfig
from saudi_nutrition.models import FoodProduct
from saudi_nutrition.scrapers.base_scraper import BaseScraper

PANDA_API = "https://panda.sa/api"


class PandaScraper(BaseScraper):
    """Fetch products and prices from the Panda.sa public API."""

    source_name = "panda.sa"

    def __init__(self, config: ScraperConfig | None = None) -> None:
        super().__init__(config)
        self.session.headers.update({
            "Referer": "https://panda.sa/",
            "Origin": "https://panda.sa",
        })

    def get_categories(self) -> list[dict]:
        data = self._get(f"{PANDA_API}/categories")
        categories: list[dict] = []
        for parent in data.get("en", []):
            subcategories = parent.get("categories", [])
            if subcategories:
                for sub in subcategories:
                    categories.append({
                        "id": sub["id"],
                        "name": sub["name"],
                        "parent_name": parent["name"],
                    })
            else:
                categories.append({
                    "id": parent["id"],
                    "name": parent["name"],
                    "parent_name": None,
                })
        return categories

    def scrape_products(
        self,
        category_id: int | str | None = None,
        max_pages: int | None = None,
    ) -> list[FoodProduct]:
        categories = self.get_categories()
        if category_id is not None:
            cat_id = int(category_id)
            filtered = [c for c in categories if c["id"] == cat_id]
            if not filtered:
                parent_names = {
                    c["id"]: c["name"]
                    for c in self._get(f"{PANDA_API}/categories").get("en", [])
                }
                if cat_id in parent_names:
                    parent_name = parent_names[cat_id]
                    filtered = [
                        c for c in categories if c.get("parent_name") == parent_name
                    ]
            categories = filtered

        all_products: list[FoodProduct] = []
        for idx, cat in enumerate(categories, 1):
            parent = f" ({cat['parent_name']})" if cat.get("parent_name") else ""
            print(f"[{idx}/{len(categories)}] Panda — scraping: {cat['name']}{parent}")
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
                    f"{PANDA_API}/products",
                    params={"category_id": cat_id, "page": page},
                )
            except Exception as exc:
                print(f"  Error on page {page} of {cat_name}: {exc}")
                break

            products_data = data.get("products", {}).get("data", {})
            products = products_data.get("products", [])
            has_next = products_data.get("next_page", False)
            total = products_data.get("total_records", "?")
            print(f"  [{cat_name}] page {page}: {len(products)} products (total: {total})")

            for prod in products:
                results.extend(self._parse_product(prod, parent_name))

            if not has_next or not products:
                break
            page += 1

        return results

    def _parse_product(self, product: dict, parent_category: str) -> list[FoodProduct]:
        records: list[FoodProduct] = []
        brand_name = product.get("brand", {}).get("name", "")
        category_name = product.get("category", {}).get("name", "")
        varieties = product.get("varieties", [])

        for variety in varieties:
            records.append(FoodProduct(
                product_id=str(product.get("id", "")),
                name=product.get("name", ""),
                name_ar=product.get("name_ar", ""),
                brand=brand_name,
                category=category_name,
                parent_category=parent_category,
                price_sar=str(variety.get("price", "")),
                original_price_sar=str(
                    variety.get("undiscounted_price") or variety.get("price", "")
                ),
                discount_label=variety.get("discount_label", ""),
                size=str(variety.get("size", "")),
                unit=variety.get("unit", ""),
                barcode=variety.get("barcode", ""),
                sku=variety.get("sku", ""),
                availability=(
                    "In Stock" if variety.get("availability") == 1 else "Out of Stock"
                ),
                image_url=variety.get("imageURL", ""),
                description=variety.get("description", ""),
                source=self.source_name,
            ))

        if not varieties:
            records.append(FoodProduct(
                product_id=str(product.get("id", "")),
                name=product.get("name", ""),
                name_ar=product.get("name_ar", ""),
                brand=brand_name,
                category=category_name,
                parent_category=parent_category,
                source=self.source_name,
            ))

        return records
