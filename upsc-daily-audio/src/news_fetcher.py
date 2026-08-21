from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable

import feedparser

RSS_FEEDS = {
    "National": "https://www.thehindu.com/news/national/feeder/default.rss",
    "Top News": "https://www.thehindu.com/news/feeder/default.rss",
    "Economy": "https://www.thehindu.com/business/Economy/feeder/default.rss",
    "International": "https://www.thehindu.com/news/international/feeder/default.rss",
    "Science & Environment": "https://www.thehindu.com/sci-tech/science/feeder/default.rss",
    "India News": "https://indianexpress.com/section/india/feed/",
}


@dataclass
class NewsItem:
    category: str
    title: str
    summary: str
    link: str
    published: str


def _clean(text: str) -> str:
    return " ".join(text.split())


def _fetch_feed(category: str, feed_url: str, max_per_feed: int) -> list[NewsItem]:
    items: list[NewsItem] = []
    try:
        parsed = feedparser.parse(feed_url)
        for entry in parsed.entries[:max_per_feed]:
            title = _clean(getattr(entry, "title", "") or "Untitled")
            summary = _clean(getattr(entry, "summary", "") or getattr(entry, "description", "") or "")
            link = _clean(getattr(entry, "link", "") or "")
            published = _clean(getattr(entry, "published", "") or getattr(entry, "updated", "") or "")
            items.append(
                NewsItem(
                    category=category,
                    title=title,
                    summary=summary,
                    link=link,
                    published=published,
                )
            )
    except Exception as exc:  # noqa: BLE001 - keep other feeds running
        print(f"Warning: failed to fetch {category} ({feed_url}): {exc}")
    return items


def fetch_news(max_per_feed: int = 6) -> list[NewsItem]:
    items: list[NewsItem] = []
    for category, feed_url in RSS_FEEDS.items():
        items.extend(_fetch_feed(category, feed_url, max_per_feed))
    return dedupe_items(items)


def dedupe_items(items: Iterable[NewsItem]) -> list[NewsItem]:
    seen: set[str] = set()
    unique: list[NewsItem] = []
    for item in items:
        key = item.title.lower()
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique


def format_news_for_prompt(items: list[NewsItem]) -> str:
    grouped: dict[str, list[NewsItem]] = {}
    for item in items:
        grouped.setdefault(item.category, []).append(item)

    lines: list[str] = []
    for category, category_items in grouped.items():
        lines.append(f"## {category}")
        for idx, item in enumerate(category_items, start=1):
            lines.append(f"{idx}. {item.title}")
            if item.summary:
                lines.append(f"   Summary: {item.summary}")
            if item.link:
                lines.append(f"   Link: {item.link}")
        lines.append("")
    return "\n".join(lines)


def today_label() -> str:
    return datetime.now(timezone.utc).strftime("%d %B %Y")
