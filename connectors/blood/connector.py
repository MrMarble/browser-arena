"""Blood Browser's CDP server driven with Playwright, as in its Playwright guide."""

import os
import socket
import subprocess
import time

from playwright.sync_api import sync_playwright

from arena.playwright_page import PlaywrightPageConnector

PORT = 9222


class Blood(PlaywrightPageConnector):
    name = "blood"

    def library_version(self):
        return os.environ["BLOOD_VERSION"]

    def launch(self, headless, browser):
        command = ["blood-browser", "serve", "--cdp", "--port", str(PORT)]
        self.server = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self._wait_for_port()
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.connect_over_cdp(f"http://127.0.0.1:{PORT}")
        self.page = self.browser.new_page()
        return {"browser_version": self.browser.version}

    def _wait_for_port(self):
        deadline = time.monotonic() + 20
        while True:
            try:
                socket.create_connection(("127.0.0.1", PORT), timeout=1).close()
                return
            except OSError:
                if time.monotonic() > deadline or self.server.poll() is not None:
                    raise
                time.sleep(0.1)

    def close(self):
        self.browser.close()
        self.playwright.stop()
        self.server.terminate()


Blood().serve()
