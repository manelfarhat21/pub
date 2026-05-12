"""
Panda.sa Product Scraper

Scrapes all products and prices from https://panda.sa/ using their public API.
"""

import argparse
import csv
import json
import os
import time
from datetime import datetime, timezone

import requests

BASE_URL = "https://panda.sa/api"
PRODUCTS_PER_PAGE = 30
REQUEST_DELAY = 0.3  # seconds between requests


def get_categories() -> list[dict]:
    """Fetch all categories and subcategories."""
    resp = requests.get(f"{BASE_URL}/categories", timeout=30)
    resp.raise_for_status()
    data = resp.json()

    categories = []
    for parent in data.get("en", []):
        parent_info = {
            "id": parent["id"],
            "name": parent["name"],
            "parent_name": None,
        }
        subcategories = parent.get("categories", [])
        if subcategories:
            for sub in subcategories:
                categories.append({
                    "id": sub["id"],
                    "name": sub["name"],
                    "parent_name": parent["name"],
                })
        else:
            categories.append(parent_info)

    return categories


def get_products(category_id: int, page: int = 1) -> dict:
    """Fetch a page of products for a given category."""
    params = {"category_id": category_id, "page": page}
    resp = requests.get(f"{BASE_URL}/products", params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def parse_product(product: dict, parent_category: str | None) -> list[dict]:
    """Parse a product dict into flat records (one per variety)."""
    records = []
    varieties = product.get("varieties", [])
    brand_name = product.get("brand", {}).get("name", "")
    category_name = product.get("category", {}).get("name", "")

    for variety in varieties:
        records.append({
            "product_id": product.get("id"),
            "name": product.get("name", ""),
            "brand": brand_name,
            "category": category_name,
            "parent_category": parent_category or "",
            "price": variety.get("price", ""),
            "original_price": variety.get("undiscounted_price") or variety.get("price", ""),
            "discount_label": variety.get("discount_label", ""),
            "size": variety.get("size", ""),
            "unit": variety.get("unit", ""),
            "barcode": variety.get("barcode", ""),
            "sku": variety.get("sku", ""),
            "availability": "In Stock" if variety.get("availability") == 1 else "Out of Stock",
            "image_url": variety.get("imageURL", ""),
            "description": variety.get("description", ""),
        })

    if not varieties:
        records.append({
            "product_id": product.get("id"),
            "name": product.get("name", ""),
            "brand": brand_name,
            "category": category_name,
            "parent_category": parent_category or "",
            "price": "",
            "original_price": "",
            "discount_label": "",
            "size": "",
            "unit": "",
            "barcode": "",
            "sku": "",
            "availability": "Unknown",
            "image_url": "",
            "description": "",
        })

    return records


def scrape_category(category: dict, max_pages: int | None = None) -> list[dict]:
    """Scrape all products from a single category."""
    cat_id = category["id"]
    cat_name = category["name"]
    parent_name = category.get("parent_name", "")
    all_products = []

    page = 1
    while True:
        if max_pages and page > max_pages:
            break

        try:
            data = get_products(cat_id, page)
        except requests.RequestException as e:
            print(f"  Error fetching page {page} of {cat_name}: {e}")
            break

        products_data = data.get("products", {}).get("data", {})
        products = products_data.get("products", [])
        has_next = products_data.get("next_page", False)

        for product in products:
            records = parse_product(product, parent_name)
            all_products.extend(records)

        total = products_data.get("total_records", "?")
        print(f"  [{cat_name}] Page {page}: {len(products)} products (total: {total})")

        if not has_next or not products:
            break

        page += 1
        time.sleep(REQUEST_DELAY)

    return all_products


def save_csv(products: list[dict], filepath: str) -> None:
    """Save products to a CSV file."""
    if not products:
        print("No products to save.")
        return

    fieldnames = list(products[0].keys())
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(products)

    print(f"Saved {len(products)} records to {filepath}")


def save_json(products: list[dict], filepath: str) -> None:
    """Save products to a JSON file."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(products)} records to {filepath}")


def main():
    parser = argparse.ArgumentParser(description="Scrape products from panda.sa")
    parser.add_argument(
        "--category",
        type=int,
        default=None,
        help="Scrape only a specific category ID (e.g., 311 for Fresh)",
    )
    parser.add_argument(
        "--format",
        choices=["csv", "json", "both"],
        default="both",
        help="Output format (default: both)",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=None,
        help="Max pages to scrape per category (for testing)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="output",
        help="Output directory (default: output)",
    )
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    print("Fetching categories...")
    categories = get_categories()
    print(f"Found {len(categories)} categories\n")

    if args.category:
        # Match by exact subcategory ID or by parent category ID
        filtered = [c for c in categories if c["id"] == args.category]
        if not filtered:
            resp = requests.get(f"{BASE_URL}/categories", timeout=30).json()
            parent_names = {p["id"]: p["name"] for p in resp.get("en", [])}
            if args.category in parent_names:
                parent_name = parent_names[args.category]
                filtered = [c for c in categories if c.get("parent_name") == parent_name]
        if not filtered:
            print(f"Category {args.category} not found.")
            return
        categories = filtered

    all_products = []
    for i, cat in enumerate(categories, 1):
        parent = f" ({cat['parent_name']})" if cat.get("parent_name") else ""
        print(f"[{i}/{len(categories)}] Scraping: {cat['name']}{parent}")
        products = scrape_category(cat, max_pages=args.max_pages)
        all_products.extend(products)
        print(f"  Subtotal: {len(products)} records\n")
        time.sleep(REQUEST_DELAY)

    print(f"\nTotal: {len(all_products)} product records scraped")

    base_name = f"panda_products_{timestamp}"

    if args.format in ("csv", "both"):
        save_csv(all_products, os.path.join(args.output_dir, f"{base_name}.csv"))

    if args.format in ("json", "both"):
        save_json(all_products, os.path.join(args.output_dir, f"{base_name}.json"))


if __name__ == "__main__":
    main()
