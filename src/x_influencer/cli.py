from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich import print

from x_influencer.browser import close_browser, launch_browser
from x_influencer.config import Settings
from x_influencer.db import OutreachRepository
from x_influencer.discovery import discover_influencers
from x_influencer.outreach import send_dm

app = typer.Typer(add_completion=False)


@app.command()
def login(
    storage_state: Path = typer.Option(..., help="Path to save Playwright storage state."),
) -> None:
    """Log into X and save a browser session."""
    settings = Settings()
    if not settings.username or not settings.password:
        raise typer.BadParameter("X_USERNAME and X_PASSWORD must be set in environment.")

    session = launch_browser(
        headless=settings.headless,
        storage_state=None,
        user_agent=settings.user_agent,
    )
    page = session.page
    page.goto("https://x.com/login")
    page.wait_for_timeout(2000)

    page.locator("input[name='text']").fill(settings.username)
    page.locator("div[data-testid='LoginForm_Login_Button']").click()
    page.wait_for_timeout(2000)

    password_field = page.locator("input[name='password']")
    if password_field.count() == 0 and settings.email:
        page.locator("input[name='text']").fill(settings.email)
        page.locator("div[data-testid='LoginForm_Login_Button']").click()
        page.wait_for_timeout(1500)

    page.locator("input[name='password']").fill(settings.password)
    page.locator("div[data-testid='LoginForm_Login_Button']").click()
    page.wait_for_timeout(3000)

    close_browser(session, storage_state=storage_state)
    print("[green]Saved session state to[/green]", storage_state)


@app.command()
def discover(
    query: str = typer.Option(..., help="Search query for influencer discovery."),
    min_followers: int = typer.Option(1000, help="Minimum follower threshold."),
    limit: int = typer.Option(20, help="Max profiles to collect."),
    storage_state: Optional[Path] = typer.Option(None, help="Path to Playwright storage state."),
) -> None:
    """Discover influencers and store them in the database."""
    settings = Settings()
    session = launch_browser(
        headless=settings.headless,
        storage_state=storage_state,
        user_agent=settings.user_agent,
    )
    profiles = discover_influencers(
        session.page,
        query=query,
        min_followers=min_followers,
        limit=limit,
    )
    close_browser(session, storage_state=storage_state)

    repo = OutreachRepository(settings.db_path)
    repo.upsert_influencers(profiles)

    print(f"[cyan]Discovered {len(profiles)} influencers[/cyan]")


@app.command("dm")
def send_outreach(
    message: str = typer.Option(..., help="Message template. Use {name} or {handle}."),
    limit: int = typer.Option(10, help="Maximum DMs to send."),
    storage_state: Optional[Path] = typer.Option(None, help="Path to Playwright storage state."),
) -> None:
    """Send outreach DMs to pending influencers."""
    settings = Settings()
    repo = OutreachRepository(settings.db_path)
    pending = repo.list_pending_dm(limit=limit)
    if not pending:
        print("[yellow]No pending influencers to DM.[/yellow]")
        return

    session = launch_browser(
        headless=settings.headless,
        storage_state=storage_state,
        user_agent=settings.user_agent,
    )

    for profile in pending:
        result = send_dm(session.page, profile, message)
        repo.record_outreach(result)
        status = "[green]sent[/green]" if result.status == "sent" else result.status
        print(f"{profile.handle}: {status}")

    close_browser(session, storage_state=storage_state)
