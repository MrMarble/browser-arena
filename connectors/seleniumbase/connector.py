"""SeleniumBase Pure CDP Mode, as in its CDP Mode guide."""

from importlib.metadata import version

from seleniumbase import sb_cdp

from arena.connector import Connector

EXECUTABLES = {"chrome": "/usr/bin/google-chrome", "chromium": "/usr/bin/chromium"}


class SeleniumBase(Connector):
    name = "seleniumbase"

    def library_version(self):
        return version("seleniumbase")

    def launch(self, headless, browser):
        self.sb = sb_cdp.Chrome(headless=headless, browser_executable_path=EXECUTABLES[browser], sandbox=False)
        return {"browser_version": self.sb.get_user_agent().split("Chrome/")[-1].split(" ")[0]}

    def goto(self, url):
        self.sb.goto(url)

    def click(self, selector):
        self.sb.click(selector)

    def type(self, selector, text):
        self.sb.type(selector, text)

    def wait(self, selector=None, seconds=None):
        if selector:
            self.sb.find_element(selector)
        elif seconds is not None:
            self.sb.sleep(seconds)

    def text(self, selector):
        return self.sb.get_text(selector)

    def html(self):
        return self.sb.get_page_source()

    def close(self):
        self.sb.quit()


SeleniumBase().serve()
