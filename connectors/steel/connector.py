"""Steel Browser's server, connected to with Playwright over CDP as in its guide."""

import os
import subprocess
import time

from playwright.sync_api import Error, sync_playwright

from arena.playwright_page import PlaywrightPageConnector

URL = "127.0.0.1:3000"


class Steel(PlaywrightPageConnector):
    name = "steel"

    def library_version(self):
        return os.environ["STEEL_VERSION"]  # the image digest: it has no version tags

    def launch(self, headless, browser):
        environment = os.environ | {"CHROME_HEADLESS": str(headless).lower(), "DISABLE_CHROME_SANDBOX": "true"}
        self.server = subprocess.Popen(
            ["node", "/app/api/build/index.js"],
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.playwright = sync_playwright().start()
        self.browser = self._connect()
        context = self.browser.contexts[0]
        self.page = context.pages[0] if context.pages else context.new_page()
        return {"browser_version": self.browser.version}

    def _connect(self):
        # The server listens before its browser is up, so retry until the connection is accepted.
        deadline = time.monotonic() + 45
        while True:
            try:
                return self.playwright.chromium.connect_over_cdp(f"ws://{URL}")
            except Error:
                if time.monotonic() > deadline or self.server.poll() is not None:
                    raise
                time.sleep(0.2)

    def close(self):
        self.browser.close()
        self.playwright.stop()
        self.server.terminate()


Steel().serve()
