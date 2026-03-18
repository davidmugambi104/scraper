"""Configuration values for the scraping system."""

from pathlib import Path

BASE_URL = "https://realpython.github.io/fake-jobs/"

REQUEST_TIMEOUT_SECONDS = 20
RETRY_TOTAL = 3
RETRY_BACKOFF_FACTOR = 0.5
RETRY_STATUS_CODES = (429, 500, 502, 503, 504)

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)
HEADERS = {"User-Agent": USER_AGENT}

DATA_DIR = Path("data")
LOG_DIR = Path("logs")

CSV_FILENAME = "jobs.csv"
JSON_FILENAME = "jobs.json"
LOG_FILENAME = "scraper.log"

SELENIUM_PAGELOAD_TIMEOUT_SECONDS = 30
SELENIUM_HEADLESS = True
