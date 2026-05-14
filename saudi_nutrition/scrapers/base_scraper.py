"""Abstract base class for all grocery-store scrapers."""

from __future__ import annotations

import time
from abc import ABC, abstractmethod

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from saudi_nutrition.config import ScraperConfig
from saudi_nutrition.models import FoodProduct


class BaseScraper(ABC):
    """Base scraper with shared HTTP helpers and rate-limiting."""

    source_name: str = "unknown"

    def __init__(self, config: ScraperConfig | None = None) -> None:
        self.config = config or ScraperConfig()
        self.session = self._build_session()

    def _build_session(self) -> requests.Session:
        session = requests.Session()
        session.headers.update({
            "User-Agent": self.config.user_agent,
            "Accept": "application/json",
            "Accept-Language": "en-US,en;q=0.9,ar;q=0.8",
        })
        retry = Retry(
            total=self.config.max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        return session

    def _get(self, url: str, params: dict | None = None) -> dict:
        """Perform a GET request with rate-limiting."""
        time.sleep(self.config.request_delay)
        resp = self.session.get(
            url, params=params, timeout=self.config.request_timeout
        )
        resp.raise_for_status()
        return resp.json()

    @abstractmethod
    def get_categories(self) -> list[dict]:
        """Return a list of category dicts with at least 'id' and 'name'."""

    @abstractmethod
    def scrape_products(
        self,
        category_id: int | str | None = None,
        max_pages: int | None = None,
    ) -> list[FoodProduct]:
        """Scrape products, optionally filtered by *category_id*."""
