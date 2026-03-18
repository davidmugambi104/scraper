"""Utility functions for logging, normalization, validation, and persistence."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

CANONICAL_COLUMNS = [
    "title",
    "company",
    "location",
    "date_posted",
    "source_url",
    "scraped_at",
]


def ensure_directories(*paths: Path) -> None:
    for path in paths:
        path.mkdir(parents=True, exist_ok=True)


def configure_logging(log_file: Path, log_level: str = "INFO") -> logging.Logger:
    logger = logging.getLogger("job_scraper")
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    return logger


def normalize_whitespace(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(str(value).strip().split())


def clean_job_record(record: dict[str, Any]) -> dict[str, str]:
    cleaned = {
        "title": normalize_whitespace(record.get("title")) or "Unknown",
        "company": normalize_whitespace(record.get("company")) or "Unknown",
        "location": normalize_whitespace(record.get("location")) or "Unknown",
        "date_posted": normalize_whitespace(record.get("date_posted")) or "Unknown",
        "source_url": normalize_whitespace(record.get("source_url")),
        "scraped_at": normalize_whitespace(record.get("scraped_at"))
        or datetime.now(timezone.utc).isoformat(),
    }
    return cleaned


def validate_job_record(record: dict[str, Any]) -> bool:
    title = normalize_whitespace(record.get("title"))
    company = normalize_whitespace(record.get("company"))
    location = normalize_whitespace(record.get("location"))

    # Reject records that failed to extract the basic identity of a job post.
    return any([title and title != "Unknown", company and company != "Unknown", location and location != "Unknown"])


def deduplicate_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[tuple[str, str, str, str]] = set()
    unique_records: list[dict[str, Any]] = []

    for record in records:
        key = (
            normalize_whitespace(record.get("title")),
            normalize_whitespace(record.get("company")),
            normalize_whitespace(record.get("location")),
            normalize_whitespace(record.get("date_posted")),
        )
        if key in seen:
            continue
        seen.add(key)
        unique_records.append(record)

    return unique_records


def records_to_dataframe(records: list[dict[str, Any]]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame(columns=CANONICAL_COLUMNS)

    dataframe = pd.DataFrame(records)
    for column in CANONICAL_COLUMNS:
        if column not in dataframe.columns:
            dataframe[column] = ""

    return dataframe[CANONICAL_COLUMNS]


def write_outputs(records: list[dict[str, Any]], csv_path: Path, json_path: Path) -> None:
    dataframe = records_to_dataframe(records)
    dataframe.to_csv(csv_path, index=False)

    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(records, handle, ensure_ascii=False, indent=2)
