"""CloakBrowser as in its quickstart."""

from importlib.metadata import version

from cloakbrowser import launch

from arena.playwright_page import PlaywrightPageConnector


class CloakBrowser(PlaywrightPageConnector):
    name = "cloakbrowser"

    def library_version(self):
        return version("cloakbrowser")

    def launch(self, headless, browser):
        self.browser = launch(headless=headless)
        self.page = self.browser.new_page()
        return {"browser_version": self.browser.version}

    def close(self):
        self.browser.close()


CloakBrowser().serve()
