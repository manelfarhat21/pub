"""Export scraped products to CSV, JSON or Excel."""

from __future__ import annotations

import csv
import json
import os

from saudi_nutrition.models import FoodProduct


def export_csv(products: list[FoodProduct], filepath: str) -> None:
    """Write products to a CSV file."""
    if not products:
        print("No products to export.")
        return
    rows = [p.to_flat_dict() for p in products]
    fieldnames = list(rows[0].keys())
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    with open(filepath, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} products → {filepath}")


def export_json(products: list[FoodProduct], filepath: str) -> None:
    """Write products to a JSON file."""
    if not products:
        print("No products to export.")
        return
    rows = [p.to_flat_dict() for p in products]
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=2)
    print(f"Saved {len(rows)} products → {filepath}")


def export_summary_json(summary: dict, filepath: str) -> None:
    """Write analysis summary to a JSON file."""
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    print(f"Saved summary → {filepath}")
