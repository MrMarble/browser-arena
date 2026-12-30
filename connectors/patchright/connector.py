"""Patchright as its README's "best practice" recommends: persistent context, no fixed viewport."""

import tempfile
from importlib.metadata import version

from patchright.sync_api import sync_playwright

from arena.playwright_page import PlaywrightPageConnector


class Patchright(PlaywrightPageConnector):
    name = "patchright"

    def library_version(self):
        return version("patchright")

    def launch(self, headless, browser):
        self.playwright = sync_playwright().start()
        self.context = self.playwright.chromium.launch_persistent_context(
            user_data_dir=tempfile.mkdtemp(),
            headless=headless,
            no_viewport=True,
            channel="chrome" if browser == "chrome" else None,
            executable_path="/usr/bin/chromium" if browser == "chromium" else None,
        )
        self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
        assert self.context.browser
        return {"browser_version": self.context.browser.version}

    def close(self):
        self.context.close()
        self.playwright.stop()


Patchright().serve()
