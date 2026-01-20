from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright


@dataclass
class BrowserSession:
    browser: Browser
    context: BrowserContext
    page: Page


def launch_browser(
    *,
    headless: bool,
    storage_state: Optional[Path],
    user_agent: Optional[str],
) -> BrowserSession:
    playwright = sync_playwright().start()
    browser = playwright.chromium.launch(headless=headless)
    context_kwargs: dict[str, object] = {}
    if storage_state and storage_state.exists():
        context_kwargs["storage_state"] = str(storage_state)
    if user_agent:
        context_kwargs["user_agent"] = user_agent
    context = browser.new_context(**context_kwargs)
    page = context.new_page()
    page.set_default_timeout(15000)
    return BrowserSession(browser=browser, context=context, page=page)


def close_browser(session: BrowserSession, *, storage_state: Optional[Path]) -> None:
    if storage_state:
        storage_state.parent.mkdir(parents=True, exist_ok=True)
        session.context.storage_state(path=str(storage_state))
    session.context.close()
    session.browser.close()
