"""Stock Playwright: default API, no extra flags or patches."""

from importlib.metadata import version

from playwright.sync_api import sync_playwright

from arena.playwright_page import PlaywrightPageConnector


class Playwright(PlaywrightPageConnector):
    name = "playwright"

    def library_version(self):
        return version("playwright")

    def launch(self, headless, browser):
        self.playwright = sync_playwright().start()
        engine = self.playwright.firefox if browser == "firefox" else self.playwright.chromium
        self.browser = engine.launch(
            headless=headless,
            channel="chrome" if browser == "chrome" else None,
            executable_path="/usr/bin/chromium" if browser == "chromium" else None,
        )
        self.page = self.browser.new_page()
        return {"browser_version": self.browser.version}

    def close(self):
        self.browser.close()
        self.playwright.stop()


Playwright().serve()
