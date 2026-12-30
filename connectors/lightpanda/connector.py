"""Lightpanda's CDP server driven with Playwright, as in the lightpanda-python README."""

from importlib.metadata import version

from lightpanda import CDPServer
from playwright.sync_api import sync_playwright

from arena.playwright_page import PlaywrightPageConnector


class Lightpanda(PlaywrightPageConnector):
    name = "lightpanda"

    def library_version(self):
        return version("lightpanda")

    def launch(self, headless, browser):
        self.server = CDPServer()
        self.server.__enter__()
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.connect_over_cdp(self.server.ws_endpoint)
        self.page = self.browser.new_context().new_page()
        return {"browser_version": self.browser.version}

    def close(self):
        self.browser.close()
        self.playwright.stop()
        self.server.__exit__(None, None, None)


Lightpanda().serve()
