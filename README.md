# LinkedIn Auto-Apply Bot

> **Warning**: Automating LinkedIn may violate LinkedIn's Terms of Service and could risk account restrictions.
> Use responsibly, review each application, and prefer `--dry-run` when validating changes.

A minimal Playwright-based script to automate LinkedIn Easy Apply job applications.
The bot logs in, searches for jobs by keyword/location, and attempts to apply to listings.

## Requirements

- Python 3.10+
- [Playwright](https://playwright.dev/python/) and browser binaries

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

## Setup

Create a `.env` file or export the following variables:

```bash
export LINKEDIN_EMAIL="you@example.com"
export LINKEDIN_PASSWORD="your_password"
```

## Usage

```bash
python src/linkedin_bot.py \
  --keywords "Software Engineer" \
  --location "Istanbul" \
  --max-pages 2 \
  --max-applications 10 \
  --dry-run
```

### Options

- `--no-easy-apply-only`: include non-Easy Apply roles.
- `--dry-run`: do not submit applications, only simulate.
- `--headless`: run without UI.
- `--slow-mo`: delay (ms) between actions (default: 200).

## Notes

- This script is best-effort and may require selectors to be updated.
- Some forms contain custom questions that require manual input.
- Keep your resume and profile up to date to maximize success.
