"""Moli's CDP server driven with Playwright, as in its README."""

import os
import socket
import subprocess
import time

from playwright.sync_api import sync_playwright

from arena.playwright_page import PlaywrightPageConnector

PORT = 9222


class Moli(PlaywrightPageConnector):
    name = "moli"

    def library_version(self):
        return os.environ["MOLI_VERSION"]

    def launch(self, headless, browser):
        # `--layout` gives real geometry and coordinate input; without it the server is DOM only.
        command = ["moli", "serve", "--layout"]
        self.server = subprocess.Popen(
            command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        self._wait_for_port()
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.connect_over_cdp(f"http://127.0.0.1:{PORT}")
        context = self.browser.contexts[0] if self.browser.contexts else self.browser.new_context()
        self.page = context.pages[0] if context.pages else context.new_page()
        return {"browser_version": self.browser.version}

    def _wait_for_port(self):
        deadline = time.monotonic() + 30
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


Moli().serve()
