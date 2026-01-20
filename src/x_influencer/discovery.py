from __future__ import annotations

from datetime import datetime
from urllib.parse import quote_plus

from playwright.sync_api import Page

from x_influencer.models import InfluencerProfile


def discover_influencers(
    page: Page,
    *,
    query: str,
    min_followers: int,
    limit: int,
) -> list[InfluencerProfile]:
    search_url = f"https://x.com/search?q={quote_plus(query)}&f=user"
    page.goto(search_url)
    page.wait_for_timeout(2000)

    profiles: list[InfluencerProfile] = []
    seen_handles: set[str] = set()

    while len(profiles) < limit:
        cards = page.locator("article div[data-testid='UserCell']").all()
        for card in cards:
            handle_locator = card.locator("a[href^='/']").first
            handle = _extract_handle(handle_locator.get_attribute("href"))
            if not handle or handle in seen_handles:
                continue

            name = card.locator("div[dir='auto'] span").first.text_content() or handle
            bio = card.locator("div[data-testid='UserDescription']").text_content() or ""
            followers_text = card.locator("span:has-text('Followers')").text_content() or ""
            followers = _parse_count(followers_text)
            if followers < min_followers:
                seen_handles.add(handle)
                continue

            profiles.append(
                InfluencerProfile(
                    handle=handle,
                    name=name.strip(),
                    bio=bio.strip(),
                    followers=followers,
                    following=None,
                    location=None,
                    profile_url=f"https://x.com/{handle}",
                    discovered_at=datetime.utcnow(),
                )
            )
            seen_handles.add(handle)
            if len(profiles) >= limit:
                break

        page.mouse.wheel(0, 1200)
        page.wait_for_timeout(1500)

        if page.locator("text=Something went wrong").count() > 0:
            break

    return profiles


def _extract_handle(href: str | None) -> str | None:
    if not href:
        return None
    parts = href.strip("/").split("/")
    if not parts:
        return None
    return parts[0]


def _parse_count(text: str) -> int:
    normalized = text.replace("Followers", "").strip().replace(",", "")
    if not normalized:
        return 0
    try:
        if normalized.endswith("K"):
            return int(float(normalized[:-1]) * 1000)
        if normalized.endswith("M"):
            return int(float(normalized[:-1]) * 1_000_000)
        return int(float(normalized))
    except ValueError:
        return 0
