"""Fortress's launcher driven with Playwright over CDP, with the flags its own SDK passes."""

import os
import socket
import subprocess
import tempfile
import time

from playwright.sync_api import sync_playwright

from arena.playwright_page import PlaywrightPageConnector

PORT = 9222


class Fortress(PlaywrightPageConnector):
    name = "fortress"

    def library_version(self):
        return os.environ["FORTRESS_VERSION"]

    def launch(self, headless, browser):
        command = [
            "/opt/fortress-v153/tilion",
            f"--remote-debugging-port={PORT}",
            f"--user-data-dir={tempfile.mkdtemp()}",
        ]
        command.append("--no-sandbox")  # required in Docker
        command.append("--no-first-run")  # the first-run dialog blocks a headed launch
        if headless:
            command.append("--headless=new")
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


Fortress().serve()
