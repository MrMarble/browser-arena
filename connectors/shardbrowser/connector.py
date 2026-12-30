"""ShardBrowser as in the shardx quickstart: a random profile, driven with Patchright over CDP."""

from importlib.metadata import version

from patchright.sync_api import sync_playwright
from shardx import ShardX

from arena.playwright_page import PlaywrightPageConnector


class ShardBrowser(PlaywrightPageConnector):
    name = "shardbrowser"

    def library_version(self):
        return version("shardx")

    def launch(self, headless, browser):
        sdk = ShardX()
        self.session = sdk.launch(sdk.create_profile(), cdp=True, headless=headless, extra_args=["--no-sandbox"])
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.connect_over_cdp(self.session.cdp_url)
        context = self.browser.contexts[0]
        # Opening a second tab fails now and then in headless mode.
        self.page = context.pages[0] if context.pages else context.new_page()
        return {"browser_version": self.browser.version}

    def close(self):
        self.browser.close()
        self.playwright.stop()
        self.session.stop()


ShardBrowser().serve()
