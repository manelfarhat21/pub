#!/usr/bin/env python3
"""
Saudi Nutrition Project — CLI entry point.

Scrape Saudi grocery stores (Panda, Danube), enrich products with
nutritional facts from OpenFoodFacts / USDA, and export the results.

Usage examples
--------------
  python main.py                                 # scrape all sources
  python main.py --source panda                  # Panda only
  python main.py --source danube --max-pages 2   # quick Danube test
  python main.py --category 311                  # single Panda category
  python main.py --enrich openfoodfacts          # use OpenFoodFacts
  python main.py --enrich usda                   # use USDA FoodData
  python main.py --enrich all                    # both providers
  python main.py --format both --analyze         # export + analysis
"""

from __future__ import annotations

import argparse
import os
from datetime import datetime, timezone

from saudi_nutrition.config import AppConfig
from saudi_nutrition.scrapers.panda_scraper import PandaScraper
from saudi_nutrition.scrapers.danube_scraper import DanubeScraper
from saudi_nutrition.nutrition.openfoodfacts import OpenFoodFactsProvider
from saudi_nutrition.nutrition.usda import USDAProvider
from saudi_nutrition.analysis.analyzer import NutritionAnalyzer
from saudi_nutrition.exporter import export_csv, export_json, export_summary_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Saudi Nutrition Project — scrape food data, nutrition & prices",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--source",
        choices=["panda", "danube", "all"],
        default="all",
        help="Which store(s) to scrape (default: all)",
    )
    parser.add_argument(
        "--category",
        type=str,
        default=None,
        help="Filter by category ID (store-specific)",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=None,
        help="Limit pages per category (for testing)",
    )
    parser.add_argument(
        "--enrich",
        choices=["none", "openfoodfacts", "usda", "all"],
        default="openfoodfacts",
        help="Nutrition enrichment source (default: openfoodfacts)",
    )
    parser.add_argument(
        "--format",
        choices=["csv", "json", "both"],
        default="both",
        help="Output format (default: both)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="output",
        help="Output directory (default: output)",
    )
    parser.add_argument(
        "--analyze",
        action="store_true",
        default=True,
        help="Print analysis summary (default: on)",
    )
    parser.add_argument(
        "--no-analyze",
        dest="analyze",
        action="store_false",
        help="Skip analysis summary",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config = AppConfig()
    os.makedirs(args.output_dir, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime(config.output.timestamp_format)

    all_products = []

    if args.source in ("panda", "all"):
        print("\n" + "=" * 50)
        print("  PANDA.SA — Scraping products")
        print("=" * 50 + "\n")
        scraper = PandaScraper(config.scraper)
        products = scraper.scrape_products(
            category_id=args.category, max_pages=args.max_pages
        )
        all_products.extend(products)
        print(f"Panda: {len(products)} products scraped\n")

    if args.source in ("danube", "all"):
        print("\n" + "=" * 50)
        print("  DANUBE.SA — Scraping products")
        print("=" * 50 + "\n")
        scraper = DanubeScraper(config.scraper)
        products = scraper.scrape_products(
            category_id=args.category, max_pages=args.max_pages
        )
        all_products.extend(products)
        print(f"Danube: {len(products)} products scraped\n")

    if not all_products:
        print("No products scraped. Exiting.")
        return

    print(f"\nTotal products scraped: {len(all_products)}\n")

    if args.enrich != "none":
        print("=" * 50)
        print("  ENRICHING WITH NUTRITION DATA")
        print("=" * 50 + "\n")

        if args.enrich in ("openfoodfacts", "all"):
            print("→ OpenFoodFacts enrichment …")
            off = OpenFoodFactsProvider(config.api)
            all_products = off.enrich_products(all_products)

        if args.enrich in ("usda", "all"):
            print("→ USDA FoodData Central enrichment …")
            usda = USDAProvider(config.api)
            all_products = usda.enrich_products(all_products)

    base = f"saudi_nutrition_{timestamp}"

    if args.format in ("csv", "both"):
        export_csv(all_products, os.path.join(args.output_dir, f"{base}.csv"))
    if args.format in ("json", "both"):
        export_json(all_products, os.path.join(args.output_dir, f"{base}.json"))

    if args.analyze:
        analyzer = NutritionAnalyzer(all_products)
        analyzer.print_summary()

        summary = {
            "overview": analyzer.summary(),
            "price_range": analyzer.price_range(),
            "nutrition_averages": analyzer.nutrition_averages(),
            "cheapest_by_calorie": analyzer.cheapest_by_calorie(),
            "healthiest_options": analyzer.healthiest_options(),
        }
        export_summary_json(
            summary, os.path.join(args.output_dir, f"{base}_analysis.json")
        )

    print("\nDone! Check the output/ directory for results.")


if __name__ == "__main__":
    main()
