"""Stock Selenium. Docker requires `--no-sandbox`."""

import time
from importlib.metadata import version

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from arena.connector import Connector

TIMEOUT = 30


def start(headless, browser):
    if browser == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        return webdriver.Firefox(options=options)
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    if headless:
        options.add_argument("--headless=new")
    service = None
    if browser == "chromium":
        options.binary_location = "/usr/bin/chromium"
        service = webdriver.ChromeService("/usr/bin/chromedriver")  # Debian's, matching its Chromium
    return webdriver.Chrome(options=options, service=service)


class Selenium(Connector):
    name = "selenium"

    def library_version(self):
        return version("selenium")

    def launch(self, headless, browser):
        self.driver = start(headless, browser)
        return {"browser_version": self.driver.capabilities["browserVersion"]}

    def goto(self, url):
        self.driver.get(url)

    def _find(self, selector):
        return WebDriverWait(self.driver, TIMEOUT).until(lambda d: d.find_element(By.CSS_SELECTOR, selector))

    def click(self, selector):
        self._find(selector).click()

    def type(self, selector, text):
        self._find(selector).send_keys(text)

    def wait(self, selector=None, seconds=None):
        if selector:
            self._find(selector)
        elif seconds is not None:
            time.sleep(seconds)

    def text(self, selector):
        return self._find(selector).text

    def html(self):
        return self.driver.page_source

    def close(self):
        self.driver.quit()


if __name__ == "__main__":
    Selenium().serve()
