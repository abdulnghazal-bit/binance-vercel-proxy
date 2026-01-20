from __future__ import annotations

from datetime import datetime

from playwright.sync_api import Page

from x_influencer.models import InfluencerProfile, OutreachResult


def send_dm(page: Page, profile: InfluencerProfile, message: str) -> OutreachResult:
    page.goto(profile.profile_url)
    page.wait_for_timeout(2000)

    message_button = page.locator("div[data-testid='DMButton']")
    if message_button.count() == 0:
        return OutreachResult(
            handle=profile.handle,
            status="skipped",
            notes="DM not available",
            sent_at=datetime.utcnow(),
        )

    message_button.first.click()
    page.wait_for_timeout(1500)

    text_box = page.locator("div[data-testid='dmComposerTextInput']")
    if text_box.count() == 0:
        return OutreachResult(
            handle=profile.handle,
            status="failed",
            notes="Composer not found",
            sent_at=datetime.utcnow(),
        )

    rendered = message.format(name=profile.name, handle=profile.handle)
    text_box.click()
    page.keyboard.type(rendered)

    send_button = page.locator("div[data-testid='dmComposerSendButton']")
    if send_button.count() == 0:
        return OutreachResult(
            handle=profile.handle,
            status="failed",
            notes="Send button not available",
            sent_at=datetime.utcnow(),
        )

    send_button.click()
    page.wait_for_timeout(1000)

    return OutreachResult(
        handle=profile.handle,
        status="sent",
        notes=None,
        sent_at=datetime.utcnow(),
    )
