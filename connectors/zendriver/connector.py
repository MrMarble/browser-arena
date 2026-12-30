"""Stock zendriver. Docker requires `sandbox=False`."""

from importlib.metadata import version

import zendriver

from arena.nodriver_page import NodriverPageConnector

EXECUTABLES = {"chrome": "/usr/bin/google-chrome", "chromium": "/usr/bin/chromium"}


class Zendriver(NodriverPageConnector):
    name = "zendriver"

    def library_version(self):
        return version("zendriver")

    def launch(self, headless, browser):
        self.browser = self._run(
            zendriver.start(headless=headless, browser_executable_path=EXECUTABLES[browser], sandbox=False)
        )
        return {"browser_version": self.browser.info["Browser"].split("/")[-1]}

    def close(self):
        self._run(self.browser.stop())


Zendriver().serve()
