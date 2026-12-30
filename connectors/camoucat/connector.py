"""Camoucat (formerly Camoufox) as in its quickstart."""

from importlib.metadata import version

from camoucat.sync_api import Camoucat

from arena.playwright_page import PlaywrightPageConnector


class CamoucatConnector(PlaywrightPageConnector):
    name = "camoucat"

    def library_version(self):
        return version("camoucat")

    def launch(self, headless, browser):
        self.camoucat = Camoucat(headless=headless)
        self.browser = self.camoucat.__enter__()
        self.page = self.browser.new_page()
        return {"browser_version": self.browser.version}

    def close(self):
        self.camoucat.__exit__(None, None, None)


CamoucatConnector().serve()
