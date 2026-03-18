# Project Description

This repository contains a production-style Python web scraping system for extracting job listings from:

- https://realpython.github.io/fake-jobs/

## What Was Created

A modular scraping project with a clean separation of responsibilities:

- `scraper/config.py`: Centralized configuration (URLs, retries, headers, paths, Selenium settings).
- `scraper/scraper.py`: HTTP client, retry strategy, page fetching, crawl loop, optional Selenium fallback.
- `scraper/parser.py`: HTML parsing logic for job fields and pagination discovery.
- `scraper/utils.py`: Logging setup, data cleaning, record validation, deduplication, CSV/JSON writing.
- `scraper/main.py`: CLI entrypoint and orchestration pipeline.
- `scraper/__init__.py`: Package initializer.
- `requirements.txt`: Project dependencies.
- `README.md`: Usage and project overview.
- `data/`: Output files directory.
- `logs/`: Log files directory.

## Implemented Features

1. Scrapes job listings from the target URL.
2. Extracts:
   - Job title
   - Company name
   - Location
   - Date posted (when present)
3. Supports pagination traversal when a next page exists.
4. Cleans and normalizes data:
   - Trims and normalizes whitespace
   - Handles missing values gracefully
   - Removes duplicates
5. Stores output in:
   - CSV (`data/jobs.csv`)
   - JSON (`data/jobs.json`)
6. Adds structured logging for:
   - Successful scraping events
   - Errors/exceptions
7. Includes error handling:
   - Request retries with backoff
   - Graceful handling of missing/partial fields
8. Optional Selenium fallback for JS-heavy pages.
9. Command-line execution via `python -m scraper.main`.

## Execution Status

The scraper was run successfully and produced:

- `data/jobs.csv`
- `data/jobs.json`
- `logs/scraper.log`

## Notes

- The codebase is organized for reuse and extension (new sites/parsers can be added with minimal refactoring).
- In this environment, using a local virtual environment (`.venv`) is recommended for dependency reliability.
# scraper
