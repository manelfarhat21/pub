# Panda.sa Product Scraper

A Python scraper that extracts all products and their prices from [panda.sa](https://panda.sa/) using their public API.

## Features

- Fetches all product categories and subcategories
- Scrapes all products with prices, brands, sizes, discounts, and availability
- Supports filtering by category
- Exports to CSV and JSON
- Rate-limiting to be respectful to the server
- Concurrent scraping for faster results

## Requirements

- Python 3.10+

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Scrape all products

```bash
python scraper.py
```

### Scrape a specific category

```bash
python scraper.py --category 311    # Fresh
python scraper.py --category 238    # Snacks
```

### Output format

```bash
python scraper.py --format csv      # CSV (default)
python scraper.py --format json     # JSON
python scraper.py --format both     # Both CSV and JSON
```

### Limit pages per category (for testing)

```bash
python scraper.py --max-pages 2
```

### Output

Results are saved to the `output/` directory:
- `panda_products_YYYYMMDD_HHMMSS.csv`
- `panda_products_YYYYMMDD_HHMMSS.json`

## Data Fields

| Field | Description |
|-------|-------------|
| product_id | Unique product identifier |
| name | Product name |
| brand | Brand name |
| category | Category name |
| parent_category | Parent category name |
| price | Current selling price (SAR) |
| original_price | Original price before discount (SAR) |
| discount_label | Discount percentage label |
| size | Product size/weight |
| unit | Unit of measurement |
| barcode | Product barcode |
| sku | Stock keeping unit |
| availability | Whether the product is in stock |
| image_url | Product image URL |
| description | Product description |
