"""Data models used across the project."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict


@dataclass
class NutritionFacts:
    """Nutritional information per 100 g / 100 ml."""

    calories_kcal: float | None = None
    protein_g: float | None = None
    fat_g: float | None = None
    saturated_fat_g: float | None = None
    carbohydrates_g: float | None = None
    sugars_g: float | None = None
    fiber_g: float | None = None
    sodium_mg: float | None = None
    cholesterol_mg: float | None = None
    potassium_mg: float | None = None
    calcium_mg: float | None = None
    iron_mg: float | None = None
    vitamin_a_iu: float | None = None
    vitamin_c_mg: float | None = None

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class FoodProduct:
    """A single food product with price and optional nutrition data."""

    product_id: str = ""
    name: str = ""
    name_ar: str = ""
    brand: str = ""
    category: str = ""
    parent_category: str = ""
    price_sar: str = ""
    original_price_sar: str = ""
    discount_label: str = ""
    size: str = ""
    unit: str = ""
    barcode: str = ""
    sku: str = ""
    availability: str = ""
    image_url: str = ""
    description: str = ""
    source: str = ""
    nutrition: NutritionFacts = field(default_factory=NutritionFacts)

    def to_flat_dict(self) -> dict:
        """Return a flat dictionary suitable for CSV export."""
        base = {
            "product_id": self.product_id,
            "name": self.name,
            "name_ar": self.name_ar,
            "brand": self.brand,
            "category": self.category,
            "parent_category": self.parent_category,
            "price_sar": self.price_sar,
            "original_price_sar": self.original_price_sar,
            "discount_label": self.discount_label,
            "size": self.size,
            "unit": self.unit,
            "barcode": self.barcode,
            "sku": self.sku,
            "availability": self.availability,
            "image_url": self.image_url,
            "description": self.description,
            "source": self.source,
        }
        for key, value in self.nutrition.to_dict().items():
            base[f"nutrition_{key}"] = value if value is not None else ""
        return base
