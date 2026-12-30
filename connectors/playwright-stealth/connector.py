"""Stock Playwright plus `stealth_sync`, as in the tf-playwright-stealth usage example."""

from importlib.metadata import version

from playwright.sync_api import sync_playwright
from playwright_stealth import stealth_sync

from arena.playwright_page import PlaywrightPageConnector


def drop_broken_header(page):
    """The one deviation from the library: its random `accept-encoding` is often invalid (`compres`,
    `deflat`...) and Chromium then refuses to navigate. The browser sends its own instead."""
    set_headers = page.set_extra_http_headers
    page.set_extra_http_headers = lambda headers: set_headers(
        {name: value for name, value in headers.items() if name != "accept-encoding"}
    )


class PlaywrightStealth(PlaywrightPageConnector):
    name = "playwright-stealth"

    def library_version(self):
        return version("tf-playwright-stealth")

    def launch(self, headless, browser):
        self.playwright = sync_playwright().start()
        engine = self.playwright.firefox if browser == "firefox" else self.playwright.chromium
        self.browser = engine.launch(
            headless=headless,
            channel="chrome" if browser == "chrome" else None,
            executable_path="/usr/bin/chromium" if browser == "chromium" else None,
        )
        self.page = self.browser.new_page()
        drop_broken_header(self.page)
        stealth_sync(self.page)
        return {"browser_version": self.browser.version}

    def close(self):
        self.browser.close()
        self.playwright.stop()


PlaywrightStealth().serve()
