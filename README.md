# Saudi Nutrition Project 🇸🇦

Scrape food products, real market prices and nutritional facts from Saudi Arabian grocery stores.

> مشروع تغذية سعودي — جمع بيانات الأغذية والأسعار والقيم الغذائية من المتاجر السعودية

## Features

- **Multi-store scraping** — Panda.sa and Danube.sa product catalogs
- **Real market prices** — current prices in SAR with discount tracking
- **Nutrition enrichment** — automatic lookup via OpenFoodFacts (free) and USDA FoodData Central
- **Data analysis** — price ranges, nutrition averages, cheapest-by-calorie, healthiest options
- **Export** — CSV and JSON with full nutrition columns
- **Arabic support** — Arabic product names where available

## Project Structure

```
├── main.py                          # CLI entry point
├── scraper.py                       # Original Panda scraper (legacy)
├── saudi_nutrition/
│   ├── config.py                    # Configuration dataclasses
│   ├── models.py                    # FoodProduct & NutritionFacts models
│   ├── exporter.py                  # CSV / JSON export
│   ├── scrapers/
│   │   ├── base_scraper.py          # Abstract base with retry & rate-limit
│   │   ├── panda_scraper.py         # Panda.sa API scraper
│   │   └── danube_scraper.py        # Danube.sa API scraper
│   ├── nutrition/
│   │   ├── openfoodfacts.py         # OpenFoodFacts barcode & search lookup
│   │   └── usda.py                  # USDA FoodData Central API
│   └── analysis/
│       └── analyzer.py              # Summary stats & rankings
└── requirements.txt
```

## Requirements

- Python 3.10+

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

```bash
# Scrape everything (all stores + nutrition enrichment)
python main.py

# Quick test — 2 pages from Panda only
python main.py --source panda --max-pages 2

# Panda only, specific category
python main.py --source panda --category 311

# Danube only
python main.py --source danube --max-pages 2

# Skip nutrition enrichment (prices only)
python main.py --enrich none

# Use USDA instead of OpenFoodFacts
python main.py --enrich usda

# Both nutrition sources
python main.py --enrich all

# JSON output only
python main.py --format json
```

## CLI Options

| Option | Default | Description |
|--------|---------|-------------|
| `--source` | `all` | `panda`, `danube`, or `all` |
| `--category` | — | Filter by store-specific category ID |
| `--max-pages` | — | Limit pages per category (for testing) |
| `--enrich` | `openfoodfacts` | `none`, `openfoodfacts`, `usda`, or `all` |
| `--format` | `both` | `csv`, `json`, or `both` |
| `--output-dir` | `output` | Where to save files |
| `--analyze` / `--no-analyze` | on | Print & export analysis summary |

## Output

Results are saved to `output/`:

- `saudi_nutrition_YYYYMMDD_HHMMSS.csv` — all products with prices & nutrition
- `saudi_nutrition_YYYYMMDD_HHMMSS.json` — same data in JSON
- `saudi_nutrition_YYYYMMDD_HHMMSS_analysis.json` — summary statistics

### Data Fields

| Field | Description |
|-------|-------------|
| `product_id` | Unique product identifier |
| `name` | Product name (English) |
| `name_ar` | Product name (Arabic) |
| `brand` | Brand name |
| `category` | Category name |
| `parent_category` | Parent category |
| `price_sar` | Current price in SAR |
| `original_price_sar` | Original price before discount |
| `discount_label` | Discount percentage label |
| `size` | Product size / weight |
| `unit` | Unit of measurement |
| `barcode` | Product barcode |
| `sku` | Stock keeping unit |
| `availability` | In Stock / Out of Stock |
| `source` | Which store (panda.sa / danube.sa) |
| `nutrition_calories_kcal` | Calories per 100 g |
| `nutrition_protein_g` | Protein per 100 g |
| `nutrition_fat_g` | Fat per 100 g |
| `nutrition_carbohydrates_g` | Carbs per 100 g |
| `nutrition_sugars_g` | Sugars per 100 g |
| `nutrition_fiber_g` | Fiber per 100 g |
| `nutrition_sodium_mg` | Sodium per 100 g |
| … | + more micronutrients |

### Analysis Output

The analysis JSON includes:

- **Overview** — total products, enrichment rate, category/brand breakdown
- **Price range** — min / max / average prices in SAR
- **Nutrition averages** — average macros across all products
- **Cheapest by calorie** — best value foods (SAR per 100 kcal)
- **Healthiest options** — highest protein-to-sugar ratio

## Data Sources

| Source | Type | Auth |
|--------|------|------|
| [Panda.sa](https://panda.sa) | Saudi grocery prices | No key needed |
| [Danube.sa](https://www.danube.sa) | Saudi grocery prices | No key needed |
| [OpenFoodFacts](https://world.openfoodfacts.org) | Nutrition data | No key needed |
| [USDA FoodData Central](https://fdc.nal.usda.gov) | Nutrition data | Free `DEMO_KEY` (set `USDA_API_KEY` for higher limits) |

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `USDA_API_KEY` | No | USDA FoodData Central API key (defaults to `DEMO_KEY`) |

---

## الاستخدام السريع (بالعربية)

```bash
# تثبيت المتطلبات
pip install -r requirements.txt

# جمع كل البيانات
python main.py

# اختبار سريع — صفحتين فقط من بندة
python main.py --source panda --max-pages 2

# بدون بيانات غذائية (أسعار فقط)
python main.py --enrich none
```

### الملفات الناتجة

- ملف CSV مع جميع المنتجات والأسعار والقيم الغذائية
- ملف JSON بنفس البيانات
- ملف تحليل يتضمن: نطاق الأسعار، متوسط القيم الغذائية، أرخص الأطعمة حسب السعرات

## License

MIT
