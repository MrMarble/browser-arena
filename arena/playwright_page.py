"""Page operations shared by every connector driven through a Playwright-style API."""

from typing import Any

from arena.connector import Connector


class PlaywrightPageConnector(Connector):
    """Subclasses implement `launch` (setting `self.page`) and `close`."""

    page: Any  # a Playwright-like `Page`; the library differs per connector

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

    def html(self):
        return self.page.content()
