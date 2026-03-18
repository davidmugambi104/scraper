"""CLI entrypoint for the job scraping system."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from scraper import config
from scraper.scraper import JobScraper
from scraper.utils import (
    clean_job_record,
    configure_logging,
    deduplicate_records,
    ensure_directories,
    validate_job_record,
    write_outputs,
)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scrape job listings and export clean structured data."
    )
    parser.add_argument(
        "--start-url",
        default=config.BASE_URL,
        help="Starting page URL for scraping.",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=None,
        help="Optional cap on the number of pages to scrape.",
    )
    parser.add_argument(
        "--csv-path",
        default=str(config.DATA_DIR / config.CSV_FILENAME),
        help="Output path for CSV file.",
    )
    parser.add_argument(
        "--json-path",
        default=str(config.DATA_DIR / config.JSON_FILENAME),
        help="Output path for JSON file.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Logging level.",
    )
    parser.add_argument(
        "--use-selenium",
        action="store_true",
        help="Enable Selenium fallback for JavaScript-heavy pages.",
    )
    return parser


def run() -> int:
    args = build_arg_parser().parse_args()

    csv_path = Path(args.csv_path)
    json_path = Path(args.json_path)

    ensure_directories(config.DATA_DIR, config.LOG_DIR, csv_path.parent, json_path.parent)

    logger = configure_logging(
        log_file=config.LOG_DIR / config.LOG_FILENAME,
        log_level=args.log_level,
    )

    logger.info("Starting scraper")

    scraper = JobScraper(
        logger=logger,
        use_selenium_fallback=args.use_selenium,
    )

    try:
        raw_records = scraper.scrape_jobs(args.start_url, max_pages=args.max_pages)
    except Exception:
        logger.exception("Fatal scraping error")
        return 1

    cleaned_records = [clean_job_record(record) for record in raw_records]
    valid_records = [record for record in cleaned_records if validate_job_record(record)]
    unique_records = deduplicate_records(valid_records)

    try:
        write_outputs(unique_records, csv_path=csv_path, json_path=json_path)
    except Exception:
        logger.exception("Failed while writing output files")
        return 1

    logger.info(
        "Scraping successful | raw=%s | valid=%s | unique=%s",
        len(raw_records),
        len(valid_records),
        len(unique_records),
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(run())
