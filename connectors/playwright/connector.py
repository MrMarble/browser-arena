"""Stock Playwright: default API, no extra flags or patches."""

from importlib.metadata import version

from playwright.sync_api import sync_playwright

from arena.connector import Connector


class Playwright(Connector):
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

    def goto(self, url):
        self.page.goto(url)

    def click(self, selector):
        self.page.click(selector)

    def type(self, selector, text):
        self.page.locator(selector).press_sequentially(text)

    def wait(self, selector=None, seconds=None):
        if selector:
            self.page.wait_for_selector(selector)
        elif seconds is not None:
            self.page.wait_for_timeout(seconds * 1000)

    def text(self, selector):
        return self.page.locator(selector).inner_text()

    def close(self):
        self.browser.close()
        self.playwright.stop()


Playwright().serve()
