"""Obscura's CDP server driven with Playwright, as in its "Use with Playwright" guide."""

import os
import socket
import subprocess
import time

from playwright.sync_api import sync_playwright

from arena.playwright_page import PlaywrightPageConnector

PORT = 9222


class Obscura(PlaywrightPageConnector):
    name = "obscura"

    def library_version(self):
        return os.environ["OBSCURA_VERSION"]

    def launch(self, headless, browser):
        # Obscura blocks private addresses by default, and the test server is on localhost.
        command = [f"/opt/obscura/{browser}/obscura", "serve", "--port", str(PORT), "--allow-private-network"]
        if browser == "stealth":
            command.append("--stealth")
        self.server = subprocess.Popen(command, stdout=subprocess.DEVNULL)
        self._wait_for_port()
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.connect_over_cdp(f"ws://127.0.0.1:{PORT}")
        context = self.browser.contexts[0] if self.browser.contexts else self.browser.new_context()
        self.page = context.new_page()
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


Obscura().serve()
