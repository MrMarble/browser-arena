"""invisible_playwright as in its usage example."""

from importlib.metadata import version

from invisible_playwright import InvisiblePlaywright

from arena.playwright_page import PlaywrightPageConnector


class Invisible(PlaywrightPageConnector):
    name = "invisible-playwright"

    def library_version(self):
        return version("invisible-playwright")

    def launch(self, headless, browser):
        self.invisible = InvisiblePlaywright(headless=headless)
        self.browser = self.invisible.__enter__()
        self.page = self.browser.new_page()
        return {"browser_version": self.browser.version}

    def close(self):
        self.invisible.__exit__(None, None, None)


Invisible().serve()
