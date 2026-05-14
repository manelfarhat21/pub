"""Central configuration for scrapers, APIs and output settings."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass
class ScraperConfig:
    """Shared scraper settings."""

    request_delay: float = 0.4
    request_timeout: int = 30
    max_retries: int = 3
    products_per_page: int = 30
    user_agent: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    )


@dataclass
class APIConfig:
    """External API settings."""

    usda_api_key: str = field(
        default_factory=lambda: os.getenv("USDA_API_KEY", "DEMO_KEY")
    )
    usda_base_url: str = "https://api.nal.usda.gov/fdc/v1"
    openfoodfacts_base_url: str = "https://world.openfoodfacts.org/api/v2"


@dataclass
class OutputConfig:
    """Output / export settings."""

    output_dir: str = "output"
    timestamp_format: str = "%Y%m%d_%H%M%S"


@dataclass
class AppConfig:
    """Top-level application configuration."""

    scraper: ScraperConfig = field(default_factory=ScraperConfig)
    api: APIConfig = field(default_factory=APIConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
