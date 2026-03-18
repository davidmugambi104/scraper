"""Parser logic for extracting job data and pagination links from HTML."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from bs4.element import Tag


def _safe_text(element: Tag | None) -> str:
    if element is None:
        return ""
    return " ".join(element.get_text(strip=True).split())


def parse_job_cards(soup: BeautifulSoup, source_url: str) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    job_cards = soup.select("div.card-content")

    for card in job_cards:
        title = _safe_text(card.select_one("h2.title"))
        company = _safe_text(card.select_one("h3.subtitle"))
        location = _safe_text(card.select_one("p.location"))

        time_tag = card.find("time")
        if time_tag:
            date_posted = _safe_text(time_tag)
            if not date_posted and time_tag.has_attr("datetime"):
                date_posted = str(time_tag["datetime"])
        else:
            date_posted = ""

        records.append(
            {
                "title": title,
                "company": company,
                "location": location,
                "date_posted": date_posted,
                "source_url": source_url,
                "scraped_at": datetime.now(timezone.utc).isoformat(),
            }
        )

    return records


def find_next_page_url(soup: BeautifulSoup, current_url: str) -> str | None:
    next_link = soup.select_one('a[rel="next"]')
    if next_link and next_link.get("href"):
        return urljoin(current_url, str(next_link["href"]))

    candidate_links = soup.find_all("a", href=True)
    for link in candidate_links:
        label = _safe_text(link).lower()
        if any(token in label for token in ("next", "older", "more", ">>")):
            return urljoin(current_url, str(link["href"]))

    return None


def parse_page(html: str, current_url: str) -> tuple[list[dict[str, Any]], str | None]:
    soup = BeautifulSoup(html, "html.parser")
    records = parse_job_cards(soup, source_url=current_url)
    next_page_url = find_next_page_url(soup, current_url=current_url)
    return records, next_page_url
