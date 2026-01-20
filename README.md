# X Crypto Influencer Outreach

Production-ready Python project to discover crypto influencers on X (Twitter) and send outreach DMs using browser automation.

> **Compliance note**: Ensure your use of automation complies with X's Terms of Service and local laws. This project is intended for legitimate outreach with user consent and opt-out pathways.

## Features
- **Discovery**: Search X for crypto-related users and extract profile metadata.
- **Scoring**: Estimate follower counts and filter by thresholds.
- **Outreach**: Send templated DMs to discovered users (if DM is allowed).
- **Persistence**: Store discoveries and outreach status in SQLite.
- **CLI**: Production-friendly CLI with structured logging.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
playwright install chromium
```

### 1) Log in and save session state
```bash
crypto-x login --storage-state ./.secrets/state.json
```

### 2) Discover influencers
```bash
crypto-x discover \
  --query "crypto trader" \
  --min-followers 5000 \
  --limit 25 \
  --storage-state ./.secrets/state.json
```

### 3) Send outreach DMs
```bash
crypto-x dm \
  --message "Hey {name}, loved your threads on market structure. Want to chat?" \
  --limit 10 \
  --storage-state ./.secrets/state.json
```

## Configuration
Environment variables (all optional unless noted):
- `X_EMAIL` / `X_USERNAME` / `X_PASSWORD`: used only by the `login` flow.
- `X_HEADLESS` (default `true`): run browser headless or not.
- `X_DB_PATH` (default `./data/outreach.db`): SQLite database location.
- `X_USER_AGENT`: override browser user agent string.

## Notes
- The DM button is only available when the target allows DMs. The tool skips users without DM permissions.
- Store Playwright session state in a secure location and avoid committing it.

## Development
```bash
ruff check .
```

## Disclaimer
This project relies on UI automation and X's DOM structure, which can change. Consider using the official API where possible.
