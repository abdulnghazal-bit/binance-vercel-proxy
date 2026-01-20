from __future__ import annotations

from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")

    email: Optional[str] = Field(default=None, alias="X_EMAIL")
    username: Optional[str] = Field(default=None, alias="X_USERNAME")
    password: Optional[str] = Field(default=None, alias="X_PASSWORD")
    headless: bool = Field(default=True, alias="X_HEADLESS")
    db_path: Path = Field(default=Path("./data/outreach.db"), alias="X_DB_PATH")
    user_agent: Optional[str] = Field(default=None, alias="X_USER_AGENT")
