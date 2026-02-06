import argparse
import os
import time
from dataclasses import dataclass

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


@dataclass
class JobSearchConfig:
    keywords: str
    location: str
    easy_apply_only: bool = True
    max_pages: int = 1
    max_applications: int = 10
    dry_run: bool = True
    headless: bool = False
    slow_mo_ms: int = 200


class LinkedinAutoApplyBot:
    def __init__(self, email: str, password: str, config: JobSearchConfig) -> None:
        self.email = email
        self.password = password
        self.config = config

    def run(self) -> None:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=self.config.headless,
                slow_mo=self.config.slow_mo_ms,
            )
            context = browser.new_context()
            page = context.new_page()
            self._login(page)
            applied = self._search_and_apply(page)
            print(f"Total applications attempted: {applied}")
            context.close()
            browser.close()

    def _login(self, page) -> None:
        page.goto("https://www.linkedin.com/login")
        page.fill("input#username", self.email)
        page.fill("input#password", self.password)
        page.click("button[type='submit']")
        page.wait_for_load_state("networkidle")

    def _search_and_apply(self, page) -> int:
        applied_count = 0
        search_url = (
            "https://www.linkedin.com/jobs/search/?keywords={keywords}"
            "&location={location}"
        ).format(
            keywords=self.config.keywords.replace(" ", "%20"),
            location=self.config.location.replace(" ", "%20"),
        )
        page.goto(search_url)
        page.wait_for_load_state("networkidle")

        for _ in range(self.config.max_pages):
            job_cards = page.locator(".jobs-search-results__list-item")
            for idx in range(job_cards.count()):
                if applied_count >= self.config.max_applications:
                    return applied_count
                card = job_cards.nth(idx)
                card.click()
                time.sleep(1)

                if self.config.easy_apply_only:
                    easy_apply = page.locator("button.jobs-apply-button")
                    if easy_apply.count() == 0:
                        continue

                applied = self._apply_to_job(page)
                if applied:
                    applied_count += 1

            next_button = page.locator("button[aria-label='Next']")
            if next_button.count() == 0:
                break
            next_button.click()
            page.wait_for_load_state("networkidle")
        return applied_count

    def _apply_to_job(self, page) -> bool:
        if self.config.dry_run:
            print("[DRY RUN] Would apply to job listing.")
            return True

        try:
            page.click("button.jobs-apply-button")
            time.sleep(1)

            while True:
                submit_button = page.locator(
                    "button[aria-label='Submit application']"
                )
                next_button = page.locator(
                    "button[aria-label='Continue to next step']"
                )
                review_button = page.locator(
                    "button[aria-label='Review your application']"
                )

                if submit_button.count() > 0:
                    submit_button.click()
                    time.sleep(1)
                    break
                if review_button.count() > 0:
                    review_button.click()
                    time.sleep(1)
                    continue
                if next_button.count() > 0:
                    next_button.click()
                    time.sleep(1)
                    continue

                close_button = page.locator(
                    "button[aria-label='Dismiss']"
                )
                if close_button.count() > 0:
                    close_button.click()
                return False

            return True
        except PlaywrightTimeoutError:
            return False


def parse_args() -> JobSearchConfig:
    parser = argparse.ArgumentParser(
        description="LinkedIn auto-apply bot (Easy Apply focused)."
    )
    parser.add_argument("--keywords", required=True)
    parser.add_argument("--location", required=True)
    parser.add_argument("--max-pages", type=int, default=1)
    parser.add_argument("--max-applications", type=int, default=10)
    parser.add_argument("--no-easy-apply-only", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--slow-mo", type=int, default=200)
    args = parser.parse_args()

    return JobSearchConfig(
        keywords=args.keywords,
        location=args.location,
        easy_apply_only=not args.no_easy_apply_only,
        max_pages=args.max_pages,
        max_applications=args.max_applications,
        dry_run=args.dry_run,
        headless=args.headless,
        slow_mo_ms=args.slow_mo,
    )


def main() -> None:
    email = os.environ.get("LINKEDIN_EMAIL")
    password = os.environ.get("LINKEDIN_PASSWORD")
    if not email or not password:
        raise SystemExit(
            "Missing LINKEDIN_EMAIL or LINKEDIN_PASSWORD environment variables."
        )

    config = parse_args()
    bot = LinkedinAutoApplyBot(email=email, password=password, config=config)
    bot.run()


if __name__ == "__main__":
    main()
