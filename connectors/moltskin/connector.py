"""Moltskin's standalone Python SDK, as in its kernel guide: `launch_browser` plus Playwright.

The image wraps the kernel to add --no-sandbox, which Docker requires.
"""

from importlib.metadata import version

from moltskin import launch_browser
from playwright.sync_api import sync_playwright

from arena.playwright_page import PlaywrightPageConnector


class Moltskin(PlaywrightPageConnector):
    name = "moltskin"

    def library_version(self):
        return version("moltskin")

    def launch(self, headless, browser):
        self.moltskin = launch_browser(headless=headless, auto_install=False)
        self.playwright = sync_playwright().start()
        self.browser = self.moltskin.connect_playwright(self.playwright)
        self.page = self.browser.contexts[0].pages[0]
        return {"browser_version": self.browser.version}

    def close(self):
        self.browser.close()
        self.playwright.stop()
        self.moltskin.close()


Moltskin().serve()
