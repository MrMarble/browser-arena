"""Stock nodriver. Docker requires `sandbox=False`; Playwright already disables it by default."""

from importlib.metadata import version

import nodriver

from arena.nodriver_page import NodriverPageConnector

EXECUTABLES = {"chrome": "/usr/bin/google-chrome", "chromium": "/usr/bin/chromium"}


class Nodriver(NodriverPageConnector):
    name = "nodriver"

    def library_version(self):
        return version("nodriver")

    def launch(self, headless, browser):
        self.browser = self._run(
            nodriver.start(headless=headless, browser_executable_path=EXECUTABLES[browser], sandbox=False)
        )
        return {"browser_version": self.browser.info["Browser"].split("/")[-1]}

    def close(self):
        self.browser.stop()


Nodriver().serve()
