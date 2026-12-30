"""Clearcote as in its usage guide. Docker requires `--no-sandbox`."""

from importlib.metadata import version

from clearcote import launch

from arena.playwright_page import PlaywrightPageConnector


class Clearcote(PlaywrightPageConnector):
    name = "clearcote"

    def library_version(self):
        return version("clearcote")

    def launch(self, headless, browser):
        self.browser = launch(headless=headless, args=["--no-sandbox"])
        self.page = self.browser.new_page()
        # `launch` returns a context here, which has no version of its own.
        return {"browser_version": self.page.evaluate("navigator.userAgent").split("Chrome/")[-1].split(" ")[0]}

    def close(self):
        self.browser.close()


Clearcote().serve()
