"""Camoufox as in its quickstart."""

from importlib.metadata import version

from camoucat.sync_api import Camoucat

from arena.playwright_page import PlaywrightPageConnector


class CamoufoxConnector(PlaywrightPageConnector):
    name = "camoufox"

    def library_version(self):
        return version("camoucat")

    def launch(self, headless, browser):
        self.camoufox = Camoucat(headless=headless)
        self.browser = self.camoufox.__enter__()
        self.page = self.browser.new_page()
        return {"browser_version": self.browser.version}

    def close(self):
        self.camoufox.__exit__(None, None, None)


CamoufoxConnector().serve()
