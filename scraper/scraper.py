"""Scraper engine that handles HTTP fetching, retries, and optional Selenium fallback."""

from __future__ import annotations

import logging
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from scraper import config, parser


class JobScraper:
    def __init__(self, logger: logging.Logger, use_selenium_fallback: bool = False) -> None:
        self.logger = logger
        self.use_selenium_fallback = use_selenium_fallback
        self.session = self._build_session()

    def _build_session(self) -> requests.Session:
        session = requests.Session()

        retry_strategy = Retry(
            total=config.RETRY_TOTAL,
            connect=config.RETRY_TOTAL,
            read=config.RETRY_TOTAL,
            backoff_factor=config.RETRY_BACKOFF_FACTOR,
            status_forcelist=config.RETRY_STATUS_CODES,
            allowed_methods=("GET", "HEAD"),
            raise_on_status=False,
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        session.headers.update(config.HEADERS)
        return session

    def fetch_html(self, url: str) -> str:
        try:
            response = self.session.get(url, timeout=config.REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
            return response.text
        except requests.RequestException as exc:
            self.logger.exception("Request failed for %s: %s", url, exc)
            if not self.use_selenium_fallback:
                raise

            self.logger.info("Trying Selenium fallback for %s", url)
            return self.fetch_html_with_selenium(url)

    def fetch_html_with_selenium(self, url: str) -> str:
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
        except ImportError as exc:
            raise RuntimeError(
                "Selenium fallback was enabled, but selenium is not installed."
            ) from exc

        options = Options()
        if config.SELENIUM_HEADLESS:
            options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")

        driver = webdriver.Chrome(options=options)
        try:
            driver.set_page_load_timeout(config.SELENIUM_PAGELOAD_TIMEOUT_SECONDS)
            driver.get(url)
            return driver.page_source
        finally:
            driver.quit()

    def scrape_jobs(self, start_url: str, max_pages: int | None = None) -> list[dict[str, Any]]:
        all_records: list[dict[str, Any]] = []
        visited: set[str] = set()
        page_count = 0
        current_url: str | None = start_url

        while current_url and current_url not in visited:
            if max_pages is not None and page_count >= max_pages:
                self.logger.info("Reached max page limit: %s", max_pages)
                break

            self.logger.info("Scraping page: %s", current_url)
            visited.add(current_url)

            try:
                html = self.fetch_html(current_url)
            except Exception as exc:
                self.logger.error("Skipping page after fetch failure %s: %s", current_url, exc)
                break

            page_records, next_page = parser.parse_page(html, current_url)
            all_records.extend(page_records)
            page_count += 1

            self.logger.info(
                "Scraped %s jobs from page %s", len(page_records), page_count
            )
            current_url = next_page

        self.logger.info("Scraping completed. Total records collected: %s", len(all_records))
        return all_records
